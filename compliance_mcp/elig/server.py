"""MCP stdio server: `python -m compliance_mcp.elig.server`."""
from compliance_common.mcp_server import build_server

from .rules import EVALUATOR_VERSION, evaluate_elig

server = build_server("elig", EVALUATOR_VERSION, "Run the authoritative offline borrower eligibility (12 CFR 613 subpart A) rule evaluator", evaluate_elig)

if __name__ == "__main__":
    server.run()
