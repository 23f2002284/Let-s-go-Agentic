from __future__ import annotations

import argparse
import asyncio
import json
import os
import socket
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, AsyncIterator, Literal, TypedDict

import httpx
import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt
from pydantic import BaseModel

load_dotenv()

CHAT_MODEL = "gemini-2.5-flash"
LESSON_DIR = Path(__file__).resolve().parent
DB_PATH = LESSON_DIR / "ops_server.sqlite3"


# --- LangGraph Durable Ops Workflow ---

class DeployState(TypedDict):
    service: str
    target_env: str
    rollout_plan: str
    approved: bool
    approver: str
    deploy_status: str
    summary: str


def extract_text(content: Any) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(
            part.get("text", "")
            for part in content
            if isinstance(part, dict) and part.get("type") == "text"
        )
    return str(content)


async def plan_rollout(state: DeployState) -> dict:
    """Node 1: Draft a short canary rollout plan via Gemini (tokens streamed over SSE)."""
    llm = ChatGoogleGenerativeAI(model=CHAT_MODEL)
    resp = await llm.ainvoke(
        [
            SystemMessage(content="You are a Release Ops engineer. Write a crisp 2-sentence canary rollout plan."),
            HumanMessage(content=f"Plan deployment of `{state['service']}` to `{state['target_env']}`."),
        ]
    )
    return {"rollout_plan": extract_text(resp.content).strip(), "deploy_status": "planned"}


async def approval_gate(state: DeployState) -> dict:
    """Node 2: Pause durably on prod deploys until POST /threads/{id}/resume arrives."""
    if state["target_env"] != "prod":
        return {"approved": True, "approver": "auto-staging"}

    decision = interrupt(
        {
            "action": "approve_prod_deploy",
            "service": state["service"],
            "target_env": state["target_env"],
            "rollout_plan": state["rollout_plan"],
        }
    )
    return {
        "approved": bool(decision.get("approved", False)),
        "approver": decision.get("approver", "unknown"),
    }


def route_after_gate(state: DeployState) -> Literal["execute_deploy", "abort_deploy"]:
    return "execute_deploy" if state.get("approved") else "abort_deploy"


async def execute_deploy(state: DeployState) -> dict:
    """Node 3a: Execute approved deployment."""
    msg = (
        f"Deployed `{state['service']}` to `{state['target_env']}` "
        f"(approved by {state['approver']})."
    )
    return {"deploy_status": "deployed", "summary": msg}


async def abort_deploy(state: DeployState) -> dict:
    """Node 3b: Abort rejected deployment."""
    msg = (
        f"Aborted `{state['service']}` deploy to `{state['target_env']}` "
        f"(rejected by {state['approver']})."
    )
    return {"deploy_status": "aborted", "summary": msg}


def build_deploy_workflow() -> StateGraph:
    graph = StateGraph(DeployState)
    graph.add_node("plan_rollout", plan_rollout)
    graph.add_node("approval_gate", approval_gate)
    graph.add_node("execute_deploy", execute_deploy)
    graph.add_node("abort_deploy", abort_deploy)

    graph.add_edge(START, "plan_rollout")
    graph.add_edge("plan_rollout", "approval_gate")
    graph.add_conditional_edges(
        "approval_gate",
        route_after_gate,
        {"execute_deploy": "execute_deploy", "abort_deploy": "abort_deploy"},
    )
    graph.add_edge("execute_deploy", END)
    graph.add_edge("abort_deploy", END)
    return graph


# --- FastAPI Application & SSE Streaming ---

class StreamRequest(BaseModel):
    service: str
    target_env: Literal["staging", "prod"] = "prod"


class ResumeRequest(BaseModel):
    approved: bool
    approver: str = "sre-oncall@acme.io"
    note: str = ""


def sse_frame(event: str, data: dict[str, Any]) -> str:
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with AsyncSqliteSaver.from_conn_string(str(DB_PATH)) as checkpointer:
        app.state.agent = build_deploy_workflow().compile(checkpointer=checkpointer)
        yield


def create_app() -> FastAPI:
    app = FastAPI(title="Production Ops SSE Agent Server", lifespan=lifespan)

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    async def stream_graph(graph_input: Any, thread_id: str) -> AsyncIterator[str]:
        agent = app.state.agent
        config = {"configurable": {"thread_id": thread_id}}

        async for event in agent.astream_events(graph_input, config=config, version="v2"):
            kind = event["event"]
            if kind == "on_chat_model_stream":
                chunk = event["data"].get("chunk")
                text = extract_text(getattr(chunk, "content", ""))
                if text:
                    yield sse_frame("token", {"text": text})
            elif kind == "on_chain_end" and event.get("name") in (
                "plan_rollout",
                "execute_deploy",
                "abort_deploy",
            ):
                yield sse_frame("node", {"node": event["name"]})

        snapshot = await agent.aget_state(config)
        interrupts = [
            intr.value
            for task in (snapshot.tasks or [])
            for intr in (task.interrupts or [])
        ]
        if interrupts:
            yield sse_frame("interrupt", {"thread_id": thread_id, "interrupt": interrupts[0]})
        else:
            yield sse_frame(
                "done",
                {
                    "thread_id": thread_id,
                    "deploy_status": snapshot.values.get("deploy_status"),
                    "summary": snapshot.values.get("summary"),
                },
            )

    @app.post("/threads/{thread_id}/stream")
    async def start_stream(thread_id: str, req: StreamRequest):
        initial: DeployState = {
            "service": req.service,
            "target_env": req.target_env,
            "rollout_plan": "",
            "approved": False,
            "approver": "",
            "deploy_status": "pending",
            "summary": "",
        }
        return StreamingResponse(
            stream_graph(initial, thread_id),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache"},
        )

    @app.get("/threads/{thread_id}")
    async def get_thread(thread_id: str) -> dict[str, Any]:
        agent = app.state.agent
        snapshot = await agent.aget_state({"configurable": {"thread_id": thread_id}})
        interrupts = [
            intr.value
            for task in (snapshot.tasks or [])
            for intr in (task.interrupts or [])
        ]
        return {
            "thread_id": thread_id,
            "next_nodes": list(snapshot.next),
            "status": "interrupted" if interrupts else ("completed" if snapshot.values else "not_found"),
            "pending_interrupts": interrupts,
            "values": snapshot.values,
        }

    @app.post("/threads/{thread_id}/resume")
    async def resume_thread(thread_id: str, req: ResumeRequest):
        cmd = Command(
            resume={"approved": req.approved, "approver": req.approver, "note": req.note}
        )
        return StreamingResponse(
            stream_graph(cmd, thread_id),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache"},
        )

    return app


async def consume_sse(client: httpx.AsyncClient, method: str, url: str, payload: dict[str, Any]) -> list[tuple[str, dict]]:
    """Minimal SSE client parsing event/data pairs over HTTP."""
    events: list[tuple[str, dict]] = []
    event_name = "message"
    async with client.stream(method, url, json=payload, timeout=30.0) as resp:
        resp.raise_for_status()
        async for line in resp.aiter_lines():
            if line.startswith("event: "):
                event_name = line[len("event: "):].strip()
            elif line.startswith("data: "):
                data = json.loads(line[len("data: "):])
                events.append((event_name, data))
                if event_name == "token":
                    print(data["text"], end="", flush=True)
                elif event_name == "node":
                    print(f"\n  [SSE node] {data['node']}")
                elif event_name == "interrupt":
                    print(f"  [SSE interrupt] {data['interrupt']['action']} ({data['interrupt']['service']})")
                elif event_name == "done":
                    print(f"  [SSE done] status={data['deploy_status']} -> {data['summary']}")
    return events


async def run_e2e_demo() -> None:
    if DB_PATH.exists():
        DB_PATH.unlink()

    print("=== Lesson 18-03: FastAPI SSE Agent Server (astream_events + /resume) ===\n")
    app = create_app()

    # Bind a free ephemeral localhost port
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()

    config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning")
    server = uvicorn.Server(config)
    server_task = asyncio.create_task(server.serve())

    base_url = f"http://127.0.0.1:{port}"
    try:
        async with httpx.AsyncClient(base_url=base_url) as client:
            # Wait for uvicorn lifespan readiness
            for _ in range(30):
                try:
                    r = await client.get("/health")
                    if r.status_code == 200:
                        break
                except httpx.HTTPError:
                    await asyncio.sleep(0.1)

            thread_id = "ops-prod-77"
            print(f"--- 1. POST /threads/{thread_id}/stream (streams tokens until interrupt) ---")
            await consume_sse(
                client,
                "POST",
                f"/threads/{thread_id}/stream",
                {"service": "payments-gateway", "target_env": "prod"},
            )

            state_resp = (await client.get(f"/threads/{thread_id}")).json()
            print(f"\n--- 2. GET /threads/{thread_id} ---")
            print(f"Status={state_resp['status']} | next_nodes={state_resp['next_nodes']}\n")

            print(f"--- 3. POST /threads/{thread_id}/resume (approve & complete) ---")
            await consume_sse(
                client,
                "POST",
                f"/threads/{thread_id}/resume",
                {"approved": True, "approver": "vp_sre@acme.io", "note": "Canary window open"},
            )

            final_resp = (await client.get(f"/threads/{thread_id}")).json()
            print(f"\n--- 4. Final GET /threads/{thread_id} ---")
            print(f"Status={final_resp['status']} | deploy_status={final_resp['values'].get('deploy_status')}")
    finally:
        server.should_exit = True
        await server_task


def main() -> None:
    if not os.environ.get("GEMINI_API_KEY"):
        print("Error: GEMINI_API_KEY is not set. Please add it to your .env file.")
        return

    parser = argparse.ArgumentParser(description="FastAPI SSE Agent Server")
    parser.add_argument("--serve", action="store_true", help="Run standalone uvicorn server")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    if args.serve:
        uvicorn.run(create_app(), host="127.0.0.1", port=args.port)
    else:
        asyncio.run(run_e2e_demo())


if __name__ == "__main__":
    main()
