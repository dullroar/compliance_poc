"""Explicit offline entry point for bounded LLIM exception review."""
import os
import sys
from .current import evaluate_llim_exceptions
from .current_cli import run_review


def main():
    try:
        if sys.argv[1:] != ['--current-exceptions'] or os.environ.get('COMPLIANCE_RULE_TRACE'):
            raise ValueError('explicit opt-in and inactive trace required')
        return run_review(evaluate_llim_exceptions)
    except Exception:
        print('LLIM limit unavailable.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
