"""Opt-in offline entry point for the bounded LLIM source-date screen."""
import contextlib
import io
import logging
import os
import sys
from compliance_common import review_wire
from .current import evaluate_llim_current, evaluate_llim_exceptions


def main():
    try:
        if sys.argv[1:] not in (['--current-limit'], ['--current-exceptions']) or os.environ.get('COMPLIANCE_RULE_TRACE'):
            raise ValueError('explicit opt-in and inactive trace required')
        raw = sys.stdin.buffer.read(review_wire.MAX_BYTES + 1)
        if len(raw) > review_wire.MAX_BYTES:
            raise ValueError('input too large')
        request = review_wire.loads(raw)
        if not isinstance(request, dict) or set(request) != {'case', 'evidence'}:
            raise ValueError('invalid request')
        previous = logging.root.manager.disable
        logging.disable(logging.CRITICAL)
        try:
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                reader = evaluate_llim_exceptions if sys.argv[1] == '--current-exceptions' else evaluate_llim_current
                result = reader(request['case'], request['evidence'])
        finally:
            logging.disable(previous)
        response = {'state': 'unavailable', 'reason': 'unsupported_scope_or_date'} if result is None else {'state': 'evaluated', **result}
        encoded = review_wire.canonical(response)
        if len(encoded) + 1 > review_wire.MAX_BYTES:
            raise ValueError('output too large')
        sys.stdout.buffer.write(encoded + b'\n')
        return 0
    except Exception:
        print('LLIM limit unavailable.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
