"""Explicit one-shot offline entry point for the bounded ECOA clock."""
import contextlib
import io
import logging
import os
import sys

from compliance_common import review_wire
from .current import evaluate_ecoa_current
from .prompt_policy import evaluate_prompt_policy


def main():
    try:
        if sys.argv[1:] not in (["--current-clock"], ["--prompt-policy"]):
            raise ValueError("explicit opt-in required")
        if os.environ.get("COMPLIANCE_RULE_TRACE"):
            raise ValueError("trace active")
        raw = sys.stdin.buffer.read(review_wire.MAX_BYTES + 1)
        if len(raw) > review_wire.MAX_BYTES:
            raise ValueError("input too large")
        case = review_wire.loads(raw)
        # Suppress incidental evaluator output and logs. The selected rule and
        # its bounded message are returned; the raw case is not.
        previous = logging.root.manager.disable
        logging.disable(logging.CRITICAL)
        try:
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                result = (evaluate_ecoa_current(case) if sys.argv[1:] == ["--current-clock"]
                          else evaluate_prompt_policy(case))
        finally:
            logging.disable(previous)
        if result is None:
            response = {"state": "unavailable", "reason": "unsupported_scope_or_date"}
        else:
            response = {"state": "evaluated", **result}
        encoded = review_wire.canonical(response)
        if len(encoded) + 1 > review_wire.MAX_BYTES:
            raise ValueError("output too large")
        sys.stdout.buffer.write(encoded + b"\n")
        return 0
    except Exception:
        print("ECOA clock unavailable.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
