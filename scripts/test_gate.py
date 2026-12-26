"""Acceptance test 1 (the gate): "My Bike Pro won't turn on" gives MATCH on the Bike Pro guided article, 3 of 3."""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ride_remembers.gate import run_gate  # noqa: E402
from ride_remembers.kb import GUIDED_ARTICLE  # noqa: E402
from ride_remembers.memory import load  # noqa: E402

MEMBER, MESSAGE, RUNS = "CUST-1042", "My Bike Pro won't turn on", 3


async def main() -> int:
    await load()
    passed = 0
    for i in range(1, RUNS + 1):
        r = await run_gate(MEMBER, MESSAGE)
        ok = r.verdict == "MATCH" and r.article is not None and r.article.name == GUIDED_ARTICLE
        passed += ok
        print(f"run {i}: {'PASS' if ok else 'FAIL'}  raw={r.raw!r}  candidates={r.candidates}  search={r.search_text!r}")
    print(f"\nGATE: {passed}/{RUNS} {'PASS' if passed == RUNS else 'FAIL'}")
    return 0 if passed == RUNS else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
