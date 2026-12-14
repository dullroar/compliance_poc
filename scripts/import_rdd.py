#!/usr/bin/env python3
# Run me when: installing or checking a trusted offline RDD Foundation release.

import argparse
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from compliance_common.suite_data import install_release, verify_release


def main():
    parser = argparse.ArgumentParser(description="Install or check an offline RDD release")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--install", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    try:
        if args.install:
            bundle = os.environ.get("RDD_BUNDLE", "")
            if not bundle or not Path(bundle).is_absolute():
                raise ValueError("RDD_BUNDLE must be an absolute path")
            install_release(ROOT, Path(bundle), os.environ.get("RDD_BUNDLE_REVISION", ""), os.environ.get("RDD_BUNDLE_LOCK_SHA256", ""))
        else:
            verify_release(ROOT)
    except (ValueError, OSError) as exc:
        print(f"RDD release error: {exc}", file=sys.stderr)
        return 1
    print("RDD release verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
