"""MCP stdio server: `python -m compliance_mcp.respa.server`."""
from compliance_common.mcp_server import build_server

from .rules import EVALUATOR_VERSION, evaluate_respa

server = build_server("respa", EVALUATOR_VERSION, "Run the authoritative offline RESPA origination rule evaluator",
                      evaluate_respa)

if __name__ == "__main__":
    server.run()
