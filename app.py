"""Streamlit demo UI. Reuses the engine as it is.

    streamlit run app.py

Single process: Cognee is opened once, on one long-lived asyncio loop in a background thread (st.cache_resource).
Every engine and memory call runs on that loop, so the engine's background memory writes keep running between
turns. No child processes. Don't run cli.py or the test scripts while the app is running (Cognee's graph DB lock).
"""

from __future__ import annotations

import asyncio
import threading

import streamlit as st

from ride_remembers.config import members
from ride_remembers.engine import LAST_STEP, Conversation
from ride_remembers.memory import load, reset_member

st.set_page_config(page_title="Ride Remembers demo", layout="wide")


@st.cache_resource(show_spinner="Opening Cognee memory (first start can take a minute)...")
def runtime() -> asyncio.AbstractEventLoop:
    loop = asyncio.new_event_loop()
    threading.Thread(target=loop.run_forever, name="engine-loop", daemon=True).start()
    asyncio.run_coroutine_threadsafe(load(), loop).result()
    return loop


def run(coro):
    """Run a coroutine on the engine loop and wait for its result."""
    return asyncio.run_coroutine_threadsafe(coro, runtime()).result()


async def _make(member_id: str, memory_on: bool, mode: str, product: str | None) -> Conversation:
    conv = Conversation(member_id, memory_on=memory_on, mode=mode, product=product)  # built on the engine loop
    conv.greeted = True  # the app's opening already greets the member by name
    return conv


def products(member_id: str) -> list[str]:
    m = MEMBERS[member_id]
    return m.get("products") or [m["product"]]


MEMBERS = members()
ss = st.session_state


def new_conversation(member_id: str, end_current: bool = True):
    """End the current visit (flush its memory writes) and start a fresh one."""
    if end_current and ss.get("conv") is not None:
        with st.spinner("Saving this visit's memory..."):
            run(ss.conv.end())
    ps = products(member_id)
    ss.product = ps[0] if len(ps) == 1 else None  # several products: the member picks one first
    ss.conv = run(_make(member_id, ss.memory_on, ss.mode, ss.product))
    ss.visit = ss.get("visit", 0) + 1


def on_pick_product(product: str):
    ss.product = product
    ss.conv = run(_make(ss.member_id, ss.memory_on, ss.mode, product))


def on_member_change():
    ss.visit = 0
    new_conversation(ss.member_id)


def on_new_visit():
    new_conversation(ss.member_id)


def on_reset_member():
    if ss.get("conv") is not None:
        with st.spinner("Saving this visit's memory..."):
            run(ss.conv.end())
    with st.spinner(f"Clearing {MEMBERS[ss.member_id]['first_name']}'s memory..."):
        run(reset_member(ss.member_id))
    ss.visit = 0
    new_conversation(ss.member_id, end_current=False)
    ss.flash = f"{MEMBERS[ss.member_id]['name']}'s memory was reset."


runtime()

# ---------------------------------------------------------------- sidebar

with st.sidebar:
    st.header("Ride Remembers")
    st.selectbox("Member", list(MEMBERS), key="member_id", format_func=lambda m: MEMBERS[m]["name"],
                 on_change=on_member_change)
    st.toggle("Memory", value=True, key="memory_on")
    st.radio("Mode", ["agentic", "scripted"], key="mode", horizontal=True)

    if "conv" not in ss:
        new_conversation(ss.member_id, end_current=False)
    conv: Conversation = ss.conv
    # Memory and mode are fixed for a visit. Before the first message, a change applies at once.
    if not conv.log and (conv.memory_on, conv.mode) != (ss.memory_on, ss.mode):
        ss.conv = conv = run(_make(ss.member_id, ss.memory_on, ss.mode, ss.product))
    if (conv.memory_on, conv.mode) != (ss.memory_on, ss.mode):
        st.caption("Memory and mode changes apply from the next visit.")

    c1, c2 = st.columns(2)
    c1.button("New visit", on_click=on_new_visit, use_container_width=True)
    c2.button("Reset member", on_click=on_reset_member, use_container_width=True)
    if ss.get("flash"):
        st.success(ss.pop("flash"))

    st.divider()
    st.markdown(f"**Visit {ss.visit}** · {ss.product or 'no product yet'} · memory {'on' if conv.memory_on else 'off'} · {conv.mode}")
    if conv.tree_state == "active":
        st.metric("Current step", f"{conv.step_index} of {LAST_STEP}")
    elif conv.tree_state == "resolved":
        st.metric("Current step", f"{conv.step_index} (resolved)")
    elif conv.tree_state == "handed_off":
        st.metric("Current step", f"{conv.step_index} (handed off)" if conv.step_index else "handed off")
    else:
        st.metric("Current step", "-")

    if conv.case:
        st.divider()
        st.subheader(f"Case {conv.case['number']}")
        d = conv.case["Description"]
        st.markdown("**Findings**")
        for f in d["findings"] or ["(none)"]:
            st.markdown(f"- {f}")
        st.markdown("**Description (8 keys)**")
        st.json(d)

# ---------------------------------------------------------------- chat

st.title(f"Support chat · {MEMBERS[conv.member_id]['name']}")

first_name = MEMBERS[conv.member_id]["first_name"]
choices = products(conv.member_id)
with st.chat_message("assistant"):
    if len(choices) == 1:
        st.markdown(f"Hi {first_name}, I see you have a {choices[0]}. What's going on with it?")
    else:
        st.markdown(f"Hi {first_name}, which product do you need help with?")
        cols = st.columns(len(choices) + 2)
        for col, p in zip(cols, choices):
            col.button(p, key=f"product_{ss.visit}_{p}", disabled=ss.product is not None,
                       type="primary" if p == ss.product else "secondary",
                       on_click=on_pick_product, args=(p,))
if len(choices) > 1 and ss.product:
    with st.chat_message("assistant"):
        st.markdown(f"What's going on with your {ss.product}?")
for entry in conv.log:
    with st.chat_message("user"):
        st.markdown(entry["member"])
    with st.chat_message("assistant"):
        st.markdown(entry["agent"])
        st.caption(entry["event"])

if msg := st.chat_input("Describe the problem" if ss.product else "Pick a product above first",
                        disabled=ss.product is None):
    with st.chat_message("user"):
        st.markdown(msg)
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                run(conv.handle(msg))
            except Exception as e:  # keep the demo alive; the turn is not logged
                st.error(f"Engine error: {e}")
                st.stop()
    st.rerun()
