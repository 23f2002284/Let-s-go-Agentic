# WHY THIS FILE EXISTS:
# Phase 5.4.2 — Custom LangChain Callback for Per-Step Cost & Latency.
# Implements CostAndLatencyCallback(BaseCallbackHandler) keyed by run_id so
# overlapping LLM/tool calls never collide, extracts Gemini usage_metadata tokens,
# computes USD cost from a pricing table, and prints a per-step ledger.

from __future__ import annotations

import importlib.util
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from uuid import UUID

from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.messages import HumanMessage
from langchain_core.outputs import LLMResult

TRAJ_DIR = Path(__file__).resolve().parent.parent.parent / "06-evaluation" / "03-trajectory-eval"
_spec = importlib.util.spec_from_file_location("traj_agent_for_cb", TRAJ_DIR / "main.py")
assert _spec and _spec.loader
traj_agent = importlib.util.module_from_spec(_spec)
sys.modules["traj_agent_for_cb"] = traj_agent
_spec.loader.exec_module(traj_agent)

# Configurable reference pricing in USD per 1M tokens.
MODEL_PRICING_PER_1M: dict[str, dict[str, float]] = {
    "gemini-2.5-flash": {"input": 0.15, "output": 0.60},
    "gemini-2.5-pro": {"input": 1.25, "output": 10.00},
}


@dataclass(frozen=True)
class StepMetric:
    """Captured telemetry for a single LLM or Tool execution span."""

    step_index: int
    kind: str  # "LLM" | "TOOL"
    name: str
    latency_ms: float
    input_tokens: int = 0
    output_tokens: int = 0
    cost_usd: float = 0.0
    status: str = "ok"


@dataclass
class CostAndLatencyCallback(BaseCallbackHandler):
    """Thread-safe/run_id-keyed callback tracking latency, tokens, and USD cost."""

    model_name: str = "gemini-2.5-flash"
    budget_usd: float | None = None
    steps: list[StepMetric] = field(default_factory=list)
    _inflight: dict[UUID, tuple[float, str]] = field(default_factory=dict)

    def _estimate_cost(self, input_tokens: int, output_tokens: int) -> float:
        rates = MODEL_PRICING_PER_1M.get(self.model_name, {"input": 0.0, "output": 0.0})
        return (input_tokens * rates["input"] + output_tokens * rates["output"]) / 1_000_000

    def _extract_tokens(self, response: LLMResult) -> tuple[int, int]:
        """Extract input/output token counts from LangChain Gemini generations."""
        in_tok = 0
        out_tok = 0
        for gen_list in response.generations:
            for gen in gen_list:
                msg = getattr(gen, "message", None)
                usage = getattr(msg, "usage_metadata", None) if msg else None
                if isinstance(usage, dict):
                    in_tok += int(usage.get("input_tokens", 0))
                    out_tok += int(usage.get("output_tokens", 0))
        if in_tok == 0 and out_tok == 0 and response.llm_output:
            token_usage = response.llm_output.get("token_usage", {})
            in_tok = int(token_usage.get("prompt_tokens", 0))
            out_tok = int(token_usage.get("completion_tokens", 0))
        return in_tok, out_tok

    def on_chat_model_start(
        self,
        serialized: dict[str, Any],
        messages: list[list[Any]],
        *,
        run_id: UUID,
        **kwargs: Any,
    ) -> None:
        name = (serialized or {}).get("id", [self.model_name])[-1]
        self._inflight[run_id] = (time.perf_counter(), str(name))

    def on_llm_end(
        self,
        response: LLMResult,
        *,
        run_id: UUID,
        **kwargs: Any,
    ) -> None:
        started, name = self._inflight.pop(run_id, (time.perf_counter(), self.model_name))
        latency_ms = round((time.perf_counter() - started) * 1000, 1)
        in_tok, out_tok = self._extract_tokens(response)
        cost_usd = self._estimate_cost(in_tok, out_tok)

        self.steps.append(
            StepMetric(
                step_index=len(self.steps) + 1,
                kind="LLM",
                name=name,
                latency_ms=latency_ms,
                input_tokens=in_tok,
                output_tokens=out_tok,
                cost_usd=cost_usd,
                status="ok",
            )
        )
        if self.budget_usd is not None and self.total_cost_usd > self.budget_usd:
            raise RuntimeError(
                f"Run budget exceeded: ${self.total_cost_usd:.6f} > ${self.budget_usd:.6f}"
            )

    def on_llm_error(
        self,
        error: BaseException,
        *,
        run_id: UUID,
        **kwargs: Any,
    ) -> None:
        started, name = self._inflight.pop(run_id, (time.perf_counter(), self.model_name))
        self.steps.append(
            StepMetric(
                step_index=len(self.steps) + 1,
                kind="LLM",
                name=name,
                latency_ms=round((time.perf_counter() - started) * 1000, 1),
                status=f"error: {type(error).__name__}",
            )
        )

    def on_tool_start(
        self,
        serialized: dict[str, Any],
        input_str: str,
        *,
        run_id: UUID,
        **kwargs: Any,
    ) -> None:
        name = (serialized or {}).get("name", "unknown_tool")
        self._inflight[run_id] = (time.perf_counter(), str(name))

    def on_tool_end(
        self,
        output: Any,
        *,
        run_id: UUID,
        **kwargs: Any,
    ) -> None:
        started, name = self._inflight.pop(run_id, (time.perf_counter(), "unknown_tool"))
        self.steps.append(
            StepMetric(
                step_index=len(self.steps) + 1,
                kind="TOOL",
                name=name,
                latency_ms=round((time.perf_counter() - started) * 1000, 1),
                status="ok",
            )
        )

    def on_tool_error(
        self,
        error: BaseException,
        *,
        run_id: UUID,
        **kwargs: Any,
    ) -> None:
        started, name = self._inflight.pop(run_id, (time.perf_counter(), "unknown_tool"))
        self.steps.append(
            StepMetric(
                step_index=len(self.steps) + 1,
                kind="TOOL",
                name=name,
                latency_ms=round((time.perf_counter() - started) * 1000, 1),
                status=f"error: {type(error).__name__}",
            )
        )

    @property
    def total_cost_usd(self) -> float:
        return sum(s.cost_usd for s in self.steps)

    @property
    def total_tokens(self) -> tuple[int, int]:
        return (
            sum(s.input_tokens for s in self.steps),
            sum(s.output_tokens for s in self.steps),
        )

    def print_ledger(self) -> None:
        print("\n=== Per-Step Cost & Latency Ledger ===")
        for s in self.steps:
            tok_info = (
                f"in={s.input_tokens} out={s.output_tokens} cost=${s.cost_usd:.6f}"
                if s.kind == "LLM"
                else "in=-   out=-   cost=-"
            )
            print(
                f"  #{s.step_index} [{s.kind:<4}] {s.name:<24} | "
                f"{s.latency_ms:>7.1f}ms | {tok_info} | {s.status}"
            )
        total_in, total_out = self.total_tokens
        total_ms = sum(s.latency_ms for s in self.steps)
        print(
            f"TOTAL: steps={len(self.steps)} | step_time={total_ms:.1f}ms | "
            f"tokens(in={total_in}, out={total_out}) | est_cost=${self.total_cost_usd:.6f}"
        )


def main() -> None:
    api_key = traj_agent.get_api_key()
    traj_agent.unit_tools._fetch_workspace_record = lambda ws_id: {
        "ws_alpha99": {"plan": "Pro", "monthly_limit": 2_000_000, "status": "active"}
    }.get(ws_id)

    app = traj_agent.build_agent(api_key)
    tracker = CostAndLatencyCallback(model_name=traj_agent.CHAT_MODEL, budget_usd=0.05)

    question = (
        "Check workspace ws_alpha99 and calculate its overage cost if it sent "
        "2,400,000 events at $0.002 per extra event."
    )
    print(f"Q: {question}")
    result = app.invoke(
        {"messages": [HumanMessage(content=question)], "steps": 0},
        config={"callbacks": [tracker]},
    )

    print(f"\nA: {result['messages'][-1].content}")
    tracker.print_ledger()
    assert len(tracker.steps) >= 3, "Expected multiple LLM + Tool steps tracked."
    assert tracker.total_tokens[0] > 0, "Expected non-zero input token count."


if __name__ == "__main__":
    main()
