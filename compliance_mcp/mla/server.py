"""MCP stdio server: `python -m compliance_mcp.mla.server`."""
from compliance_common.mcp_server import build_server

from .rules import EVALUATOR_VERSION, evaluate_mla

server = build_server("mla", EVALUATOR_VERSION, "Run the authoritative offline Military Lending Act rule evaluator", evaluate_mla)

if __name__ == "__main__":
    server.run()
