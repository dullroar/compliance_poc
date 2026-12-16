"""Bounded one-shot offline review. JSON stdin and role-specific JSON stdout."""
import contextlib
import io
import logging
import sys

from compliance_common import review_views, review_wire


def main():
    try:
        arguments = sys.argv[1:]
        if arguments not in ([], ["--march-fixture"]):
            raise ValueError("unrecognized review argument")
        data = sys.stdin.buffer.read(review_wire.MAX_BYTES + 1)
        if len(data) > review_wire.MAX_BYTES:
            raise ValueError("input too large")
        # Evaluators must not write loan facts into the transport or logs.
        previous = logging.root.manager.disable
        logging.disable(logging.CRITICAL)
        try:
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                response, _, _ = review_views.assemble(data, march_fixture=bool(arguments))
        finally:
            logging.disable(previous)
        encoded = review_wire.canonical(response)
        if len(encoded) + 1 > review_wire.MAX_BYTES:
            raise ValueError("output too large")
        sys.stdout.buffer.write(encoded + b"\n")
        return 0
    except Exception:
        print("Review unavailable.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
