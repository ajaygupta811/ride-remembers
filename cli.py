"""Chat with the agent in the terminal. One run of this program = one visit (one app session).

    python cli.py --member CUST-1042            # memory on
    python cli.py --member CUST-1042 --no-memory
    python cli.py --member CUST-1042 --mode agentic
Type 'bye' (or Ctrl-D) to leave; the visit's memory writes are flushed before exit.
"""

import argparse
import asyncio
import json

from ride_remembers.engine import Conversation
from ride_remembers.memory import load

LEAVE = {"bye", "quit", "exit", "leave"}


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--member", default="CUST-1042")
    ap.add_argument("--no-memory", action="store_true")
    ap.add_argument("--mode", choices=["scripted", "agentic"], default="scripted")
    args = ap.parse_args()
    await load()
    conv = Conversation(args.member, memory_on=not args.no_memory, mode=args.mode)
    print(f"[{args.member}, memory {'off' if args.no_memory else 'on'}, {args.mode}] type 'bye' to leave\n")
    while True:
        try:
            msg = (await asyncio.to_thread(input, "you> ")).strip()
        except EOFError:
            break
        if not msg:
            continue
        if msg.lower() in LEAVE:
            break
        turn = await conv.handle(msg)
        print(f"agent> {turn.reply}\n        [{turn.event}]\n")
        if conv.tree_state in ("resolved", "handed_off") and conv.case:
            print(json.dumps(conv.case, indent=2))
    print("(saving memory...)")
    await conv.end()


if __name__ == "__main__":
    asyncio.run(main())
