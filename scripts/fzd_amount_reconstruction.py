#!/usr/bin/env python3
# Run me when: you need to reproduce the separate building and contents amount check.
"""Read one canonical FZD case on stdin and reconstruct its bounded amount comparison."""
import json
import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from compliance_mcp.fzd.amounts import reconstruct_amount  # noqa: E402

case = json.load(sys.stdin, parse_float=Decimal)
print(json.dumps(reconstruct_amount(case), sort_keys=True))
