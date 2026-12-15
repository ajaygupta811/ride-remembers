"""LLM calls go through Cognee's LLMGateway, so they use the LLM_PROVIDER / LLM_API_KEY in the .env Cognee reads.

The LLM only classifies and writes wording (L1). Every call is counted for the D10 experiment.
"""

from __future__ import annotations

from .config import setup_cognee

setup_cognee()
from cognee.infrastructure.llm.LLMGateway import LLMGateway  # noqa: E402

CALLS = {"count": 0}


async def complete(system_prompt: str, text: str) -> str:
    CALLS["count"] += 1
    out = await LLMGateway.acreate_structured_output(text_input=text, system_prompt=system_prompt, response_model=str)
    return (out or "").strip()
