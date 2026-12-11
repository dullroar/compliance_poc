"""MCP stdio server: `python -m compliance_mcp.fcra.server`."""
from compliance_common.mcp_server import build_server

from .rules import EVALUATOR_VERSION, evaluate_fcra

server = build_server("fcra", EVALUATOR_VERSION, "Run the authoritative offline FCRA notice rule evaluator", evaluate_fcra)

if __name__ == "__main__":
    server.run()
