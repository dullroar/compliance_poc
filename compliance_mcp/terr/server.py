"""MCP stdio server: `python -m compliance_mcp.terr.server`."""
from compliance_common.mcp_server import build_server

from .rules import EVALUATOR_VERSION, evaluate_terr

server = build_server("terr", EVALUATOR_VERSION, "Run the authoritative offline loans and chartered territory (12 CFR 614.4070) rule evaluator", evaluate_terr)

if __name__ == "__main__":
    server.run()
