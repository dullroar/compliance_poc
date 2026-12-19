"""Explicit offline entry point for a conditional released MAPR comparison."""
import contextlib
import io
import logging
import os
import sys
from compliance_common import review_wire
from .current import evaluate_mapr_current


def main():
    try:
        if sys.argv[1:] != ['--current-mapr'] or os.environ.get('COMPLIANCE_RULE_TRACE'):
            raise ValueError('explicit opt-in and inactive trace required')
        raw = sys.stdin.buffer.read(review_wire.MAX_BYTES + 1)
        if len(raw) > review_wire.MAX_BYTES:
            raise ValueError('input too large')
        evidence = review_wire.loads(raw)
        previous = logging.root.manager.disable
        logging.disable(logging.CRITICAL)
        try:
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                result = evaluate_mapr_current(evidence)
        finally:
            logging.disable(previous)
        response = {'state': 'unavailable', 'reason': 'unsupported_scope_or_date'} if result is None else {'state': 'evaluated', **result}
        encoded = review_wire.canonical(response)
        if len(encoded) + 1 > review_wire.MAX_BYTES:
            raise ValueError('output too large')
        sys.stdout.buffer.write(encoded + b'\n')
        return 0
    except Exception:
        print('MLA MAPR unavailable.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
