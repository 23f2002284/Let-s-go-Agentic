"""Non-checkpointed Runtime dependency injection context (v7)."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any


class IdempotentLedger:
    """In-memory payout ledger enforcing exactly-once settlement via idempotency_key."""

    def __init__(self) -> None:
        self._records: dict[str, dict[str, Any]] = {}
        self.payout_count: int = 0

    def pay(self, idempotency_key: str, vendor: str, amount_usd: float) -> dict[str, Any]:
        if idempotency_key in self._records:
            return {**self._records[idempotency_key], "replayed": True}
        self.payout_count += 1
        rec = {
            "idempotency_key": idempotency_key,
            "vendor": vendor,
            "amount_usd": amount_usd,
            "payout_ref": f"PAY-{self.payout_count:04d}",
            "replayed": False,
        }
        self._records[idempotency_key] = rec
        return rec


@dataclass
class DeskContext:
    """Injected per-invocation via ``context=...`` — NEVER stored inside ClaimState!"""

    tenant_id: str
    auto_approve_limit: float = 1_000.0
    manager_limit: float = 10_000.0
    sanctions_client: Callable[[str], dict[str, Any]] = field(
        default=lambda vendor: {"flagged": False, "source": "default"}
    )
    policy_lookup: Callable[[str], dict[str, Any]] = field(
        default=lambda category: {"category": category, "max_auto": 1_000.0, "requires_po": True}
    )
    ledger_client: IdempotentLedger = field(default_factory=IdempotentLedger)
    use_live_llm: bool = True
    memo_fn: Callable[[dict[str, Any]], str] | None = None
