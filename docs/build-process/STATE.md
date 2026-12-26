# STATE

The running build log from the hackathon, kept as an honest record of what passed and when. Resume from
[`docs/DESIGN_DECISIONS.md`](../DESIGN_DECISIONS.md) plus this file. Locked decisions L1 to L10 are not re-debated.

> Renamed 2026-12-21: the demo content now uses the fictional Ridewell brand (Bike Pro, Bike Classic, Tread One,
> Care Plan), and the static inputs moved to `data/spec/`. Entries below use the new names; the results were
> recorded with the earlier content. The live tests have not been re-run since the rename.

## Phase

**Acceptance tests 1, 2 and 3 pass** (2026-12-15): gate 3/3; Path 1 end to end with the real LLM in fresh processes. `.env` fixed; Cognee now uses OpenAI for the LLM and embeddings
(`openai/text-embedding-3-large`). The earlier keyless load used a local embedding model, so `.cognee_data/` was wiped
and reloaded (a dataset can't mix embedding models). Load + 3 gate runs: about 3 minutes.

**Agentic step loop** (2026-12-15, branch `agentic-step-loop`): `--mode scripted|agentic`, default now `agentic`.
Code runs Before (turn limit 21, per-step clarify limit 2, current step) and After (validate, retry once, fixed
fallback, one case, exact reason strings). The LLM picks one tool per turn: `record_result(fixed|failed|support)`,
`ask_member`, `answer_side_question` (in-memory KB search + one answer call), `request_human(person|part)` (L8/L7).
Mode is fixed per visit. No Cognee calls in the agentic step loop.

## Acceptance tests

| # | Test | Command | Status |
| --- | --- | --- | --- |
| 1 | Gate: "My Bike Pro won't turn on" → `MATCH` guided article, 3/3 | `python scripts/test_gate.py` | **PASS 3/3.** Candidates: guided Bike Pro, Bike Classic, Bike Pro adapter; verdict `MATCH\|BikePro-No-Power-Guided` each run |
| 2 | Path 1: fresh process, return visit starts at step 3, case has 8 keys + findings from both visits | `python scripts/test_path1.py` | **PASS.** Return visit starts at step 3; case 00001031, 8 keys, findings Steps 1 to 5 (2 from visit 1, 3 from visit 2), reason `Guided troubleshooting step requires support`. LLM calls: visit 1 = 3, visit 2 = 4 |
| 3 | Memory off → step 1; memory on → step 3 | same script | **PASS** |
| 2a | Path 1, agentic mode | `python scripts/test_path1.py --mode agentic --runs 3` | **PASS 3/3.** Same outcomes as scripted. LLM calls: visit 1 = 3, visit 2 = 4 (0 retries, 0 fallbacks), same as scripted |
| 5 | Agentic tools at step 3: side question; request a person | `python scripts/test_agentic_tools.py` | **PASS 3/3 each**, plus one-case-per-conversation check. Side-question turn = 2 LLM calls |
| 4 | Stretch: Jordan on B-17 escalates after step 1 | — | Not started (gate: Path 1 end to end by 2:30 PT) |

## What exists

- `ride_remembers/config.py`: paths, static inputs (steps, rules, schema, members), `TURN_LIMIT = 21` (L7 overrides
  engine_rules' 15), Cognee storage under `.cognee_data/` (git-ignored).
- `ride_remembers/kb.py`: the 4 articles in `support_kb` with canonical names. The gate verdict is checked against them.
  - `KB-101` → `BikePro-No-Power-Guided` (guided), `KB-102` → `BikeClassic-No-Power`,
    `KB-103` → `Care-Plan-Coverage`, `KB-104` → `BikePro-Power-Adapter-Replacement`.
  - Only one guided step list is loaded. The JSON inputs are never loaded.
- `ride_remembers/memory.py`: `load()`, `scoped_recall()` (refuses any dataset outside
  `[member_<id>, support_kb, past_cases]`), and history records as append-only versions
  (`HISTORY_RECORD vN … RECORD_JSON {...}`) in `member_<id>`, read back with lexical chunk recall; the latest version wins.
- `ride_remembers/gate.py`: L2 gate: product + message, up to 3 distinct candidate articles (chunks mapped back to
  articles, since Cognee splits the guided article), one LLM call, one verdict line, validated in code.
- `ride_remembers/engine.py`: `Conversation`: gate every visit, resume rule (L3), one step at a time (L5), append-only
  `Step N: <finding>, <outcome>` (L6), limits and exact escalation strings (L7), one case per conversation, 8-key case
  JSON built by code and saved to `runs/cases/<number>.json` (numbers from 00001031).
- `ride_remembers/llm.py`: all LLM calls through Cognee's `LLMGateway` (uses the `.env` Cognee reads), counted.
- `cli.py`: one run = one visit. `python cli.py --member CUST-1042 [--no-memory]`, `bye` to leave.
- `app.py` (Streamlit demo, `streamlit run app.py`, port 8501): member dropdown, memory toggle, mode, New visit
  (ends the visit, flushes writes, keeps memory), Reset member (in-process `reset_member`), current step, case keys
  and findings. One process: Cognee is opened once on a long-lived asyncio loop in a background thread
  (`st.cache_resource`); no child processes. `.streamlit/config.toml` turns the file watcher off. Checked headlessly
  with Streamlit AppTest (2026-12-15): visit 1 fails steps 1-2; memory off → step 1; memory on → welcome back at
  step 3, bent pins at step 5, case with findings Steps 1-5; reset → step 1.
- Product selection (2026-12-16): Alex has `"products": ["Bike Pro", "Tread One"]` (`"product"` stays the default).
  `Conversation(product=...)` is passed to the gate's search text and the case (`Tread_One`); None = member
  default, so cli.py and tests are unchanged. The app greets first (no LLM call), shows product buttons for
  multi-product members and blocks chat until one is picked. Tread One + no-power → gate NONE → L2 case (rule L2 kept),
  no steps. Gate 3/3, Path 1 agentic 1/1 and AppTest 13/13 pass.
- `scripts/test_gate.py`, `scripts/test_path1.py` (each visit in a fresh subprocess; resets Alex's memory first).

## Done besides the tests

- `ontology/bike_support.owl`: 7 step individuals, one per step in `steps.json`
  (`Step1_AdapterLightOutlet` … `Step7_DirectTouchscreenTest`); parses with rdflib (98 triples).

## Gotchas

- `gpt-6-luna` refuses function tools on `/v1/chat/completions` unless `reasoning_effort="none"`, so the agentic
  tool call runs without reasoning. The gate and wording calls are unchanged. Switch to `/v1/responses` if reasoning is needed.
- Known limitation (agentic): one tool per turn. A reply that mixes a result and a question gets the question
  answered and the step asked again; the result is recorded on the next turn.

- Only one process can open Cognee's graph DB at a time (file lock). Test scripts run every Cognee step in a
  child process; don't run the CLI and a test at the same time.
- A dataset can't mix embedding models. If the LLM/embedding settings change, wipe `.cognee_data/` and reload.

## Implementation choices (within the locked decisions)

- **Memory writes use `extractor="gliner_demo"`** (Cognee's LLM-free graph extraction). Retrieval only needs chunks;
  this keeps writes about 18 s warm and spends no tokens. The first write in a process is about 50 s (model load).
  Writes run in the background under a lock and are flushed when the visit ends (`Conversation.end()`).
- **Seeded `member_case_*` files go to the member's own dataset** (they name CUST-1042/1043). `past_cases` holds only
  the de-identified cases (00001021, 00001024, 00001030). This keeps L8 isolation.
- Step 7 ("Always: contact support"): a `failed` outcome is turned into `support` in code.
- `classify_step` also returns `unclear` (re-ask, counts a turn), `person` (L8) and `part` (L7).
- Wording of steps and handoffs is templated in code; the LLM words only answer-only `MATCH` and `EXCEPTION` replies.
- First full `load()` took about 8 minutes (model download + extraction); later runs skip existing datasets.

## Next steps

1. Stretch (Path 1 passes; start only if before 2:30 PT): technician close + de-identified learning → `past_cases`, `improve`,
   B-17 rule in code (L9), test 4.
2. L10 experiment (5 scripted return visits) → `docs/DESIGN_DECISIONS.md`.
