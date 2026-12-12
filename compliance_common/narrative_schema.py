"""The JSON schema of what the model writes for a tool-backed agent (mirrors builders/narrative_contract.md).

The model writes one text: `examiner_narrative`, at most 80 words, two to four sentences. Code writes everything else in a result
(`reasoning`, `data_gaps_followups`, classification, status, rule trace, evidence, data quality, change assessment, provenance, the
finding lines and the loan-officer sheet). On Ollama the reply is constrained to this schema, so the model cannot answer in prose,
use other keys, or emit inline reasoning. `tests/test_agent_runner.py` checks the schema stays in step with the contract text.
"""
from __future__ import annotations

from typing import Any

MAX_NARRATIVE_WORDS = 80
MIN_SENTENCES, MAX_SENTENCES = 2, 4

NARRATIVE_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": ["narrative"],
    "properties": {
        "narrative": {
            "type": "object",
            "additionalProperties": False,
            "required": ["examiner_narrative"],
            "properties": {
                "examiner_narrative": {"type": "string"},
            },
        },
    },
}


def schema_for(templates: str = "code") -> dict[str, Any]:
    """The reply schema. The argument is kept for callers of the old option `templates`; it has no effect."""
    return NARRATIVE_SCHEMA
