"""MCP stdio server: `python -m compliance_mcp.esign.server`."""
from compliance_common.mcp_server import build_server

from .rules import EVALUATOR_VERSION, evaluate_esign

server = build_server("esign", EVALUATOR_VERSION, "Run the authoritative offline E-SIGN consumer consent (15 U.S.C. 7001) rule evaluator", evaluate_esign)

if __name__ == "__main__":
    server.run()
