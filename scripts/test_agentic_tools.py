"""Agentic tool test: one specific member reply per tool, 3 runs each, at step 3.

Single process, memory off, Cognee never opened (no load(), no recall): the state is seeded directly.
Cases go to a temporary folder, never runs/cases/, so the test never changes real case numbers.
step_index is the 1-based current step (STEPS is keyed by step_no), so step_index=3 means "on step 3".

    python scripts/test_agentic_tools.py
"""

import asyncio
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ride_remembers.config import escalation_reasons  # noqa: E402
from ride_remembers import engine  # noqa: E402
from ride_remembers.engine import STEPS, Conversation  # noqa: E402
from ride_remembers.kb import GUIDED_ARTICLE, articles  # noqa: E402
from ride_remembers.llm import CALLS  # noqa: E402

MEMBER, RUNS = "CUST-1042", 3
SEED_ATTEMPTS = ["Step 1: adapter light solid, other outlet tried, failed",
                 "Step 2: touchscreen USB-C cable reseated, failed"]


def seeded() -> Conversation:
    c = Conversation(MEMBER, memory_on=False, mode="agentic")
    c.greeted = True
    c.article = articles()[GUIDED_ARTICLE]
    c.tree_state = "active"
    c.step_index = c.start_step = 3
    c.attempts = list(SEED_ATTEMPTS)
    assert STEPS[c.step_index]["name"] == "Flywheel Cover USB-C Cable"
    return c


def n_cases() -> int:
    return len(list(engine.CASES_DIR.glob("*.json"))) if engine.CASES_DIR.exists() else 0


async def side_question() -> tuple[bool, str]:
    c = seeded()
    t = await c.handle("Is the flywheel cover cable sold separately?")
    ok = (t.event.startswith("tool answer_side_question") and c.step_index == 3 and c.attempts == SEED_ATTEMPTS
          and c.case is None and c.tree_state == "active" and bool(t.reply.strip()))
    return ok, f"[{t.event}] {t.reply!r}"


async def human() -> tuple[bool, str]:
    c = seeded()
    before = n_cases()
    t = await c.handle("Can I just talk to a person?")
    reason = (c.case or {}).get("Description", {}).get("escalation_reason")
    ok = (t.event.startswith("tool request_human person") and n_cases() - before == 1
          and reason == "Customer requested a person" and c.tree_state == "handed_off")
    return ok, f"[{t.event}] {t.reply!r}"


async def one_case_per_conversation() -> bool:
    """No LLM: two escalations in one conversation still make one case."""
    c = seeded()
    before = n_cases()
    await c._escalate("L8", "test 1")
    first = c.case["number"]
    await c._escalate("L4", "test 2")
    return n_cases() - before == 1 and c.case["number"] == first and c.escalation_reason == escalation_reasons()["L8"]


async def main() -> int:
    real = engine.CASES_DIR
    with tempfile.TemporaryDirectory(prefix="rr_cases_") as tmp:
        engine.CASES_DIR = Path(tmp)  # create_case reads this module global
        try:
            return await run_all()
        finally:
            engine.CASES_DIR = real


async def run_all() -> int:
    print(f"cases -> {engine.CASES_DIR}")
    results = {}
    for name, fn in (("answer_side_question", side_question), ("request_human", human)):
        passed = 0
        for i in range(1, RUNS + 1):
            ok, detail = await fn()
            passed += ok
            print(f"{name} run {i}: {'PASS' if ok else 'FAIL'}  {detail}")
        results[name] = passed
    one = await one_case_per_conversation()
    print(f"one case per conversation (no LLM): {'PASS' if one else 'FAIL'}")
    print()
    for name, p in results.items():
        print(f"{name}: {p}/{RUNS} {'PASS' if p == RUNS else 'FAIL'}")
    ok = all(p == RUNS for p in results.values()) and one
    print(f"\nAGENTIC TOOLS: {'PASS' if ok else 'FAIL'}  (LLM calls total {CALLS})")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
