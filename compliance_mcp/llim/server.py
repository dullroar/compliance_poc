"""MCP stdio server: `python -m compliance_mcp.llim.server`."""
from compliance_common.mcp_server import build_server

from .rules import EVALUATOR_VERSION, evaluate_llim

server = build_server("llim", EVALUATOR_VERSION, "Run the authoritative offline lending and leasing limit (12 CFR 614 subpart J) rule evaluator", evaluate_llim)

if __name__ == "__main__":
    server.run()
