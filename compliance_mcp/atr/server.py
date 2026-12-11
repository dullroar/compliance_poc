"""MCP stdio server: `python -m compliance_mcp.atr.server`."""
from compliance_common.mcp_server import build_server

from .rules import EVALUATOR_VERSION, evaluate_atr

server = build_server("atr", EVALUATOR_VERSION, "Run the authoritative offline ATR/QM (12 CFR 1026.43) rule evaluator", evaluate_atr)

if __name__ == "__main__":
    server.run()
