"""The spending guard of a build that calls the Anthropic API (AGENTS.md, "Anthropic API spending").

The operator makes the estimate and the reservation with scripts/anthropic_cost_estimator.py and gives the reservation ID to
`build run`. This module reads the ledger and never writes it. It enforces the reserved bounds in the caller:
  * one reservation pays for one run (a claim file in builds/ stops a second use);
  * the number of requests is at most the reserved attempts, and the SDK does no retry;
  * the input of each request fits the reserved input tokens (one byte is counted as one token, which is more than the real count);
  * the reserved output tokens cover `max_tokens` of the request.
The reservation stays held until the operator settles it from reliable usage or billing data.
"""
from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path
from typing import Any

from agents.backends import ANTHROPIC_MAX_TOKENS, Backend

REPO = Path(__file__).resolve().parent.parent
API_URL = "https://api.anthropic.com"          # the estimator covers the first-party API only
OVERHEAD_TOKENS = 2000                          # message framing that the byte count does not see
HOW = ("Make an estimate and a reservation first (AGENTS.md, 'Anthropic API spending'): "
       "python3 scripts/anthropic_cost_estimator.py reserve --model <model> --attempts <two for each domain> "
       f"--input-tokens <bound> --output-tokens {ANTHROPIC_MAX_TOKENS}. Then give --reservation-id.")


class SpendingRefused(RuntimeError):
    pass


def _estimator() -> Any:
    spec = importlib.util.spec_from_file_location("anthropic_cost_estimator", REPO / "scripts" / "anthropic_cost_estimator.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _reservation(estimator: Any, ledger: Path, reservation_id: str, model: str) -> dict[str, Any]:
    """The ledger row of an outstanding reservation that covers this model and this caller."""
    try:
        with estimator.locked(ledger) as (_, rows):
            spent, held, reservations = estimator.state(rows)
    except (estimator.BudgetError, OSError, KeyError, TypeError, ArithmeticError) as exc:
        raise SpendingRefused(f"cannot establish a safe budget: {exc}") from exc
    if spent is None or spent + held > estimator.BUDGET:
        raise SpendingRefused("the ledger has no verified baseline, or it exceeds the budget")
    if reservation_id not in reservations or reservations[reservation_id]["cost"] is not None:
        raise SpendingRefused(f"{reservation_id!r} is not an outstanding reservation in the ledger. {HOW}")
    row = next(r for r in rows if r.get("event") == "reservation" and r["reservation_id"] == reservation_id)
    if row.get("model") != model:
        raise SpendingRefused(f"the reservation is for the model {row.get('model')}, not {model}")
    if row.get("pricing_checked") != estimator.PRICE_CHECKED or row.get("tier") != "standard":
        raise SpendingRefused("the reservation was made with other prices or another tier; make a new one")
    if row.get("output_tokens_per_attempt", 0) < ANTHROPIC_MAX_TOKENS:
        raise SpendingRefused(f"the reservation must allow {ANTHROPIC_MAX_TOKENS} output tokens for each attempt")
    return row


class ReservedAnthropicBackend:
    """The `complete` interface of a Backend, held to the bounds of one reservation."""

    provider = "anthropic"

    def __init__(self, reservation_id: str | None, model: str, ledger: Path | None = None, client: Any | None = None) -> None:
        if not reservation_id:
            raise SpendingRefused(f"no reservation, so no provider call. {HOW}")
        estimator = _estimator()
        ledger = ledger or estimator.LEDGER
        self.model, self.client, self.calls = model, client, 0
        self.row = _reservation(estimator, ledger, reservation_id, model)
        self.claim = ledger.parent.parent / "builds" / "reservations" / f"{self.row['reservation_id']}.used"
        if self.claim.exists():
            raise SpendingRefused("this reservation already paid for a run; make a new one")

    def _client(self) -> Any:
        if self.client is None:
            import anthropic
            key = os.getenv("ANTHROPIC_API_KEY")
            if not key:
                raise SpendingRefused("ANTHROPIC_API_KEY is not set")
            self.client = anthropic.Anthropic(api_key=key, base_url=API_URL, max_retries=0)
        return self.client

    def complete(self, system: str, messages: list[dict], json_mode: bool = True, schema: dict | None = None) -> str:
        bound = len((system + json.dumps(messages, ensure_ascii=False)).encode("utf-8")) + OVERHEAD_TOKENS
        if bound > self.row["input_tokens_per_attempt"]:
            raise SpendingRefused(f"the request can have {bound} input tokens; the reservation allows {self.row['input_tokens_per_attempt']}")
        if self.calls >= self.row["attempts"]:
            raise SpendingRefused(f"the {self.row['attempts']} reserved attempts are used")
        backend = Backend("anthropic", self.model, client=self._client())
        if self.calls == 0:
            self.claim.parent.mkdir(parents=True, exist_ok=True)
            try:
                self.claim.touch(exist_ok=False)
            except FileExistsError:
                raise SpendingRefused("this reservation already paid for a run; make a new one") from None
        self.calls += 1                      # counted before the request: a request that fails can still be billed
        return backend.complete(system, messages, json_mode=json_mode, schema=schema)
