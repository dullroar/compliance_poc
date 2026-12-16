"""Opt-in offline entry point for the bounded LLIM source-date screen."""
import contextlib
import io
import logging
import os
import sys
from compliance_common import review_wire
from .current import evaluate_llim_current


def run_review(reader):
    """Read and evaluate one bounded request after the caller checks opt-in."""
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
            result = reader(request['case'], request['evidence'])
    finally:
        logging.disable(previous)
    response = {'state': 'unavailable', 'reason': 'unsupported_scope_or_date'} if result is None else {'state': 'evaluated', **result}
    encoded = review_wire.canonical(response)
    if len(encoded) + 1 > review_wire.MAX_BYTES:
        raise ValueError('output too large')
    sys.stdout.buffer.write(encoded + b'\n')
    return 0


def main():
    try:
        if sys.argv[1:] != ['--current-limit'] or os.environ.get('COMPLIANCE_RULE_TRACE'):
            raise ValueError('explicit opt-in and inactive trace required')
        return run_review(evaluate_llim_current)
    except Exception:
        print('LLIM limit unavailable.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
