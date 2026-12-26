"""Acceptance tests 2 and 3. Each visit runs in its own fresh Python process.

2. Path 1: after a fresh process, the return visit starts at step 3, and the case JSON has the 8 keys
   with findings from both visits.
3. Memory off vs on: with memory off the same return message starts at step 1; with memory on, step 3.

    python scripts/test_path1.py [--mode scripted|agentic] [--runs N]   # runs everything, N times
    python scripts/test_path1.py <visit> <mode>                        # one visit (internal)
"""

import asyncio
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

MEMBER = "CUST-1042"

VISITS = {
    # Visit 1: steps 1 and 2 fail, Alex leaves.
    "visit1": (True, [
        "My Bike Pro won't turn on",
        "The white light on the adapter is solid, I tried another outlet anyway and the bike still won't turn on.",
        "I pressed the USB-C cable into the power port on the back of the screen. Still nothing.",
    ]),
    # Test 3, memory off: same return message, must start at step 1. Writes nothing.
    "return_memory_off": (False, ["My Bike Pro still won't turn on"]),
    # Visit 2 (memory on): resumes at step 3; 3 and 4 fail, step 5 finds bent pins -> case.
    "visit2": (True, [
        "My Bike Pro still won't turn on",
        "The cable above the flywheel cover was in the top port, I pushed it in firmly. Still no power.",
        "The inner frame USB-C connection was attached, I reconnected it anyway. Still dead.",
        "I unplugged the base connector and a couple of the pins look bent.",
    ]),
}


async def run_visit(name: str, mode: str) -> dict:
    from ride_remembers.engine import CASES_DIR, Conversation
    from ride_remembers.llm import CALLS
    from ride_remembers.memory import load

    memory_on, messages = VISITS[name]
    await load()
    conv = Conversation(MEMBER, memory_on=memory_on, mode=mode)
    cases_before = len(list(CASES_DIR.glob("*.json"))) if CASES_DIR.exists() else 0
    events = []
    for m in messages:
        t = await conv.handle(m)
        events.append(t.event)
        print(f"  you> {m}\n  agent> {t.reply}\n         [{t.event}]", file=sys.stderr)
    await conv.end()
    cases_after = len(list(CASES_DIR.glob("*.json"))) if CASES_DIR.exists() else 0
    return {"start_step": conv.start_step, "events": events, "attempts": conv.attempts, "case": conv.case,
            "new_cases": cases_after - cases_before, "llm_calls": dict(CALLS)}


def spawn(name: str, mode: str) -> dict:
    print(f"\n=== {name} [{mode}] (fresh process) ===")
    p = subprocess.run([sys.executable, __file__, name, mode], cwd=ROOT, capture_output=True, text=True)
    print("\n".join(l for l in p.stderr.splitlines() if l.startswith("  ")))
    if p.returncode != 0:
        print(p.stderr[-3000:])
        raise SystemExit(f"{name} crashed")
    return json.loads(p.stdout.strip().splitlines()[-1])


async def reset() -> dict:
    from ride_remembers.memory import load, reset_member

    await load()
    await reset_member(MEMBER)
    return {}


def one_run(mode: str) -> tuple[bool, dict, dict]:
    # The parent never opens Cognee: the graph DB allows one process at a time.
    print("resetting Alex's memory (subprocess)...")
    p = subprocess.run([sys.executable, __file__, "reset"], cwd=ROOT, capture_output=True, text=True)
    if p.returncode != 0:
        print(p.stderr[-3000:])
        raise SystemExit("reset crashed")
    checks = []

    v1 = spawn("visit1", mode)
    checks.append(("visit 1 starts at step 1", v1["start_step"] == 1))
    checks.append(("visit 1 fails steps 1 and 2", [a.split(":")[0] for a in v1["attempts"]] == ["Step 1", "Step 2"]
                   and all(a.endswith(", failed") for a in v1["attempts"])))

    off = spawn("return_memory_off", mode)
    checks.append(("TEST 3: memory off starts at step 1", off["start_step"] == 1))

    v2 = spawn("visit2", mode)
    checks.append(("TEST 2/3: memory on, return visit starts at step 3", v2["start_step"] == 3))
    case = v2["case"] or {}
    d = case.get("Description", {})
    keys = ["action", "customer_id", "product_type", "guided_article", "steps_attempted", "findings",
            "escalation_reason", "agent_summary"]
    checks.append(("TEST 2: one case, 8 keys in order", list(d) == keys))
    found_steps = [f.split(":")[0] for f in d.get("findings", [])]
    checks.append(("TEST 2: findings from both visits (steps 1-5)", found_steps == [f"Step {i}" for i in range(1, 6)]))
    checks.append(("bent pins at step 5 -> support", bool(v2["attempts"]) and v2["attempts"][-1].startswith("Step 5:")
                   and v2["attempts"][-1].endswith(", support")))
    checks.append(("one case created in visit 2", v2["new_cases"] == 1))
    checks.append(("TEST 2: exact escalation reason",
                   d.get("escalation_reason") == "Guided troubleshooting step requires support"))
    print("\nCase:\n" + json.dumps(case, indent=2))

    print()
    for label, ok in checks:
        print(f"{'PASS' if ok else 'FAIL'}  {label}")
    ok = all(c[1] for c in checks)
    print(f"\nPATH 1 [{mode}]: {'PASS' if ok else 'FAIL'}  (LLM calls: visit1={v1['llm_calls']}, visit2={v2['llm_calls']})")
    return ok, v1["llm_calls"], v2["llm_calls"]


def main() -> int:
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["scripted", "agentic"], default="agentic")
    ap.add_argument("--runs", type=int, default=1)
    args = ap.parse_args()
    results = []
    for i in range(1, args.runs + 1):
        print(f"\n##### run {i}/{args.runs} [{args.mode}] #####")
        results.append(one_run(args.mode))
    passed = sum(r[0] for r in results)
    print(f"\n===== PATH 1 [{args.mode}]: {passed}/{args.runs} {'PASS' if passed == args.runs else 'FAIL'} =====")
    for i, (ok, c1, c2) in enumerate(results, 1):
        print(f"run {i}: {'PASS' if ok else 'FAIL'}  visit1={c1}  visit2={c2}")
    return 0 if passed == args.runs else 1


if __name__ == "__main__":
    if len(sys.argv) > 1 and not sys.argv[1].startswith("--"):
        fn = reset() if sys.argv[1] == "reset" else run_visit(sys.argv[1], sys.argv[2])
        print(json.dumps(asyncio.run(fn)))
    else:
        sys.exit(main())
