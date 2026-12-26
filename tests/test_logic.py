"""Offline checks on the code-owned rules (L1 to L8). Needs Cognee installed, but makes no LLM or network calls."""

import asyncio
import json
from types import SimpleNamespace

import pytest

pytest.importorskip("cognee")

from ride_remembers import agent, memory  # noqa: E402
from ride_remembers.engine import LAST_STEP, restart_step, valid_record  # noqa: E402
from ride_remembers.gate import parse_verdict  # noqa: E402
from ride_remembers.kb import GUIDED_ARTICLE  # noqa: E402


# ---- L3 resume rule

@pytest.mark.parametrize("record, expected", [
    (None, 1),
    ({}, 1),
    ({"attempts": []}, 1),
    ({"attempts": ["Step 1: light solid, failed", "Step 2: reseated cable, failed"]}, 3),
    ({"attempts": ["Step 1: light solid, failed", "Step 5: bent pins, support"]}, 2),
    ({"attempts": [f"Step {i}: x, failed" for i in range(1, 8)]}, LAST_STEP + 1),
    ({"attempts": "not a list"}, 1),
])
def test_restart_step(record, expected):
    assert restart_step(record) == expected


def test_valid_record():
    assert valid_record({"status": "open", "attempts": []})
    assert not valid_record({"status": "maybe", "attempts": []})
    assert not valid_record(None)


# ---- L2 gate verdict validation

def test_gate_accepts_known_article():
    r = parse_verdict(f"MATCH|{GUIDED_ARTICLE}")
    assert r.verdict == "MATCH" and r.article.name == GUIDED_ARTICLE


def test_gate_rejects_invented_article():
    assert parse_verdict("MATCH|Some-Made-Up-Article").verdict == "INVALID"


@pytest.mark.parametrize("raw, verdict", [
    ("", "ERROR"),
    ("CLARIFY|Which product is it?", "CLARIFY"),
    ("NONE", "NONE"),
    ("I think it's about power", "NONE"),
    (f"`MATCH|{GUIDED_ARTICLE}`", "MATCH"),
])
def test_gate_verdict_shapes(raw, verdict):
    assert parse_verdict(raw).verdict == verdict


# ---- L8 memory isolation and append-only history

def test_recall_outside_scope_is_refused():
    with pytest.raises(memory.ScopeError):
        asyncio.run(memory.scoped_recall("CUST-1042", "anything", ["member_cust_1043"], top_k=1))


def test_latest_history_version_wins():
    rec = lambda step: {"article": GUIDED_ARTICLE, "status": "open", "last_step": step, "attempts": [], "case": None}
    texts = [memory.record_text("CUST-1042", rec(1), 1), memory.record_text("CUST-1042", rec(2), 2)]
    versions = memory.parse_records(texts, GUIDED_ARTICLE)
    assert max(versions, key=lambda v: v[0])[1]["last_step"] == 2
    assert memory.parse_records(texts, "Other-Article") == []


# ---- agentic After-step validation

def _msg(*calls):
    return SimpleNamespace(content=None, tool_calls=[
        SimpleNamespace(id=f"c{i}", function=SimpleNamespace(name=n, arguments=json.dumps(a)))
        for i, (n, a) in enumerate(calls)])


STEP2 = {"step_no": 2, "name": "x", "text": "x", "support_exit_condition": None}
CONV = SimpleNamespace(step_clarifies=0)
ALLOWED = list(agent.TOOLS)


def test_valid_record_result():
    action, err = agent.validate(_msg(("record_result", {"outcome": "failed", "finding": "Cable reseated, no power."})),
                                 CONV, STEP2, ALLOWED)
    assert err == "" and action.args["finding"] == "Cable reseated, no power"


@pytest.mark.parametrize("calls", [
    [],
    [("ask_member", {"text": "Done?"}), ("ask_member", {"text": "Done?"})],
    [("record_result", {"outcome": "support", "finding": "bent pin"})],  # step 2 has no support exit
    [("record_result", {"outcome": "failed", "finding": " ".join(["word"] * 20)})],
    [("ask_member", {"text": "Call us at 555 123 4567?"})],
    [("ask_member", {"text": "See www.example.com?"})],
    [("request_human", {"reason": "manager"})],
])
def test_invalid_tool_calls_are_rejected(calls):
    action, err = agent.validate(_msg(*calls), CONV, STEP2, ALLOWED)
    assert action is None and err


def test_ask_member_removed_after_clarify_limit():
    assert "ask_member" not in agent.allowed_tools(SimpleNamespace(step_clarifies=agent.CLARIFY_LIMIT))
