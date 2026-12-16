"""Paths, static inputs and Cognee setup.

Static build inputs (steps, rules, case schema, members) are read from data/sf_export as files:
they are build docs, not memory, and are never loaded into Cognee (SEED_README).
The LLM provider and key come from the .env Cognee reads itself; this module never touches it.
"""

from __future__ import annotations

import json
import logging
import os
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
SF = DATA / "sf_export"
COGNEE_DIR = ROOT / ".cognee_data"

KB_DATASET = "peloton_kb"
CASES_DATASET = "past_cases"


def member_dataset(member_id: str) -> str:
    return "member_" + member_id.replace("-", "_").lower()


@lru_cache
def steps() -> dict:
    return json.loads((SF / "steps.json").read_text())


@lru_cache
def engine_rules() -> dict:
    return json.loads((SF / "engine_rules.json").read_text())


@lru_cache
def case_schema() -> dict:
    return json.loads((SF / "case_schema.json").read_text())


@lru_cache
def members() -> dict[str, dict]:
    return {m["member_id"]: m for m in json.loads((SF / "members.json").read_text())}


@lru_cache
def escalation_reasons() -> dict[str, str]:
    """Leaf id -> exact escalation_reason string (L7: reuse verbatim)."""
    return {
        leaf["id"]: leaf["escalation_reason"]
        for leaf in engine_rules()["leaves"]
        if leaf["escalation_reason"]
    }


# L7 (brief supersedes engine_rules' 15): 21 turns = 3 per step x 7 steps.
TURN_LIMIT = 21
CLARIFY_LIMIT = engine_rules()["limits"]["clarify_limit"]

_configured = False


def setup_cognee():
    """Import Cognee with its storage under the repo (.cognee_data, git-ignored)."""
    global _configured
    os.environ.setdefault("LOG_LEVEL", "ERROR")
    import cognee

    if not _configured:
        COGNEE_DIR.mkdir(exist_ok=True)
        cognee.config.system_root_directory(str(COGNEE_DIR / "system"))
        cognee.config.data_root_directory(str(COGNEE_DIR / "data"))
        for name in ("cognee", "litellm", "LiteLLM", "httpx"):
            logging.getLogger(name).setLevel(logging.ERROR)
        _configured = True
    return cognee
