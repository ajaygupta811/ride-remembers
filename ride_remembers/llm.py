"""LLM calls. Text calls go through Cognee's LLMGateway; agentic tool calls go straight to the OpenAI SDK.
Both use the LLM_PROVIDER / LLM_API_KEY in the .env Cognee reads (via Cognee's own config).

The LLM only classifies and writes wording (L1). Every call is counted for the D10 experiment.
"""

from __future__ import annotations

from .config import setup_cognee

setup_cognee()
from cognee.infrastructure.llm.config import get_llm_config  # noqa: E402
from cognee.infrastructure.llm.LLMGateway import LLMGateway  # noqa: E402

# count = every LLM call; agent = tool calls (incl. retries); retries / fallbacks = agentic After-step outcomes
CALLS = {"count": 0, "agent": 0, "retries": 0, "fallbacks": 0}

_client = None


async def complete(system_prompt: str, text: str) -> str:
    CALLS["count"] += 1
    out = await LLMGateway.acreate_structured_output(text_input=text, system_prompt=system_prompt, response_model=str)
    return (out or "").strip()


def _openai():
    global _client
    if _client is None:
        from openai import AsyncOpenAI

        cfg = get_llm_config()
        _client = AsyncOpenAI(api_key=cfg.llm_api_key, base_url=cfg.llm_endpoint or None)
    return _client


def _model() -> str:
    m = get_llm_config().llm_model
    return m.split("/", 1)[1] if m.startswith("openai/") else m


async def tool_call(messages: list[dict], tools: list[dict]):
    """One reasoning call: tools required, no parallel calls. Returns the assistant message."""
    CALLS["count"] += 1
    CALLS["agent"] += 1
    resp = await _openai().chat.completions.create(
        model=_model(), messages=messages, tools=tools, tool_choice="required", parallel_tool_calls=False,
        reasoning_effort="none",  # this model allows function tools on chat completions only with no reasoning
    )
    return resp.choices[0].message
