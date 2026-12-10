"""MCP stdio server: `python -m compliance_mcp.brr.server`."""
from compliance_common.mcp_server import build_server

from .rules import EVALUATOR_VERSION, evaluate_brr

server = build_server("brr", EVALUATOR_VERSION, "Run the authoritative offline Farm Credit borrower rights (12 CFR part 617) rule evaluator", evaluate_brr)

if __name__ == "__main__":
    server.run()
