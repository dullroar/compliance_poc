"""MCP stdio server: `python -m compliance_mcp.cev.server`."""
from compliance_common.mcp_server import build_server

from .rules import EVALUATOR_VERSION, evaluate_cev

server = build_server("cev", EVALUATOR_VERSION, "Run the authoritative offline collateral evaluation (12 CFR 614 subpart F) rule evaluator", evaluate_cev)

if __name__ == "__main__":
    server.run()
