from __future__ import annotations

import operator
import os
from dataclasses import dataclass
from typing import Annotated, Any, Literal, NotRequired

from dotenv import load_dotenv
from langchain.agents import AgentState, create_agent
from langchain.tools import ToolRuntime
from langchain_core.messages import HumanMessage, ToolMessage
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.types import Command

load_dotenv()

CHAT_MODEL = "gemini-2.5-flash"

TENANT_DB: dict[str, dict[str, Any]] = {
    "acme-corp": {
        "plan_tier": "starter",
        "projects": ["atlas-web", "billing-sync"],
    },
    "globex-io": {
        "plan_tier": "pro",
        "projects": ["nebula-ml", "edge-proxy"],
    },
}


@dataclass(frozen=True)
class WorkspaceContext:
    """Trusted server-side identity & tenant context (never LLM-controlled)."""

    tenant_id: str
    actor_email: str
    role: Literal["viewer", "admin"]


class WorkspaceState(AgentState):
    """Custom AgentState extended with workspace fields mutated by tools via Command."""

    active_project: NotRequired[str]
    plan_tier: NotRequired[str]
    applied_changes: NotRequired[Annotated[list[str], operator.add]]


@tool
def list_workspace_projects(runtime: ToolRuntime[WorkspaceContext, WorkspaceState]) -> str:
    """List projects belonging to the authenticated caller's tenant workspace."""
    tenant_id = runtime.context.tenant_id
    record = TENANT_DB.get(tenant_id)
    if not record:
        return f"Tenant '{tenant_id}' not found."
    return (
        f"Tenant '{tenant_id}' (plan={record['plan_tier']}) projects: "
        f"{', '.join(record['projects'])}"
    )


@tool
def switch_active_project(
    project_slug: str,
    runtime: ToolRuntime[WorkspaceContext, WorkspaceState],
) -> Command:
    """Switch the active workspace project in graph state if it belongs to the caller's tenant."""
    tenant_id = runtime.context.tenant_id
    allowed_projects = TENANT_DB.get(tenant_id, {}).get("projects", [])

    if project_slug not in allowed_projects:
        return Command(
            update={
                "messages": [
                    ToolMessage(
                        content=(
                            f"DENIED: Project '{project_slug}' does not belong to tenant '{tenant_id}'. "
                            f"Available: {allowed_projects}"
                        ),
                        tool_call_id=runtime.tool_call_id,
                    )
                ]
            }
        )

    return Command(
        update={
            "active_project": project_slug,
            "applied_changes": [f"switched_project:{project_slug}"],
            "messages": [
                ToolMessage(
                    content=f"Switched active_project to '{project_slug}' for tenant '{tenant_id}'.",
                    tool_call_id=runtime.tool_call_id,
                )
            ],
        }
    )


@tool
def upgrade_tenant_plan(
    new_tier: Literal["pro", "enterprise"],
    runtime: ToolRuntime[WorkspaceContext, WorkspaceState],
) -> Command:
    """Upgrade the authenticated tenant's billing plan (admin role required)."""
    ctx = runtime.context
    if ctx.role != "admin":
        return Command(
            update={
                "messages": [
                    ToolMessage(
                        content=(
                            f"FORBIDDEN: '{ctx.actor_email}' has role='{ctx.role}'. "
                            "Only 'admin' users can upgrade billing plans."
                        ),
                        tool_call_id=runtime.tool_call_id,
                    )
                ]
            }
        )

    TENANT_DB[ctx.tenant_id]["plan_tier"] = new_tier
    active_proj = runtime.state.get("active_project", "none")
    return Command(
        update={
            "plan_tier": new_tier,
            "applied_changes": [f"upgraded_tier:{new_tier}"],
            "messages": [
                ToolMessage(
                    content=(
                        f"Upgraded tenant '{ctx.tenant_id}' to '{new_tier}' "
                        f"(approved by {ctx.actor_email}, active_project={active_proj})."
                    ),
                    tool_call_id=runtime.tool_call_id,
                )
            ],
        }
    )


def extract_text(content: Any) -> str:
    """Normalize str or list-of-dict Gemini content blocks into plain text."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(
            part.get("text", "")
            for part in content
            if isinstance(part, dict) and part.get("type") == "text"
        ).strip()
    return str(content)


def inspect_llm_visible_schemas(tools: list[Any]) -> None:
    """Prove ToolRuntime parameters are excluded from LLM tool JSON schemas."""
    print("LLM-visible tool parameters (notice zero tenant_id / role / runtime fields):")
    for t in tools:
        schema = t.tool_call_schema.model_json_schema()
        props = list(schema.get("properties", {}).keys())
        print(f"  - {t.name}: args={props}")
    print()


def main() -> None:
    if not os.environ.get("GEMINI_API_KEY"):
        print("Error: GEMINI_API_KEY is not set. Please add it to your .env file.")
        return

    print("=== Lesson 15-03: ToolRuntime DI & Tools Returning Command(update=...) ===\n")
    tools = [list_workspace_projects, switch_active_project, upgrade_tenant_plan]
    inspect_llm_visible_schemas(tools)

    agent = create_agent(
        model=ChatGoogleGenerativeAI(model=CHAT_MODEL),
        tools=tools,
        system_prompt=(
            "You are a multi-tenant SaaS workspace assistant. Use tools to inspect projects, "
            "switch the active project, and execute requested plan upgrades. Report outcomes concisely."
        ),
        state_schema=WorkspaceState,
        context_schema=WorkspaceContext,
    )

    print("--- Scenario 1: Tenant 'acme-corp' (role='viewer') ---")
    res1 = agent.invoke(
        {
            "messages": [
                HumanMessage(
                    content="List my projects, switch active project to atlas-web, and upgrade my plan to enterprise."
                )
            ]
        },
        context=WorkspaceContext(tenant_id="acme-corp", actor_email="dev@acme.io", role="viewer"),
    )
    print(f"Answer: {extract_text(res1['messages'][-1].content)}")
    print(
        f"State -> active_project={res1.get('active_project')}, "
        f"plan_tier={res1.get('plan_tier')}, applied_changes={res1.get('applied_changes')}\n"
    )

    print("--- Scenario 2: Tenant 'globex-io' (role='admin') ---")
    res2 = agent.invoke(
        {
            "messages": [
                HumanMessage(
                    content="List my projects, switch active project to nebula-ml, and upgrade our plan to enterprise."
                )
            ]
        },
        context=WorkspaceContext(tenant_id="globex-io", actor_email="cto@globex.io", role="admin"),
    )
    print(f"Answer: {extract_text(res2['messages'][-1].content)}")
    print(
        f"State -> active_project={res2.get('active_project')}, "
        f"plan_tier={res2.get('plan_tier')}, applied_changes={res2.get('applied_changes')}\n"
    )


if __name__ == "__main__":
    main()
