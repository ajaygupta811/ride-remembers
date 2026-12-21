# Evaluation plan: memory on vs memory off

Status: plan only. Nothing here has been run yet. The current evidence is acceptance test 3 in `docs/build-process/STATE.md`, one scenario
showing that memory moves the return visit's start from step 1 to step 3. This plan turns that single check into a
small, repeatable comparison.

## Question

For returning customers, does per-customer memory make the second conversation better than the first, without
breaking correctness, isolation or cost?

"Better" means fewer repeated steps, fewer turns, a complete case history, and no wrong resumes.

## Conditions

| Factor | Levels |
| --- | --- |
| Memory | `off` (`--no-memory`: no history read or write) vs `on` |
| Step-loop mode | `scripted` vs `agentic` |
| Model | Fixed per run (record the name). Default: the model in `.env` |

That gives 4 cells. Every scenario runs in every cell.

## Scenarios

Each scenario is a short series of visits by scripted customers. Each visit runs in a fresh process (Cognee's graph DB
allows one process at a time), and the customer's memory is reset before each scenario.

| ID | Scenario | Expected with memory on | Expected with memory off |
| --- | --- | --- | --- |
| R1 to R6 | Leaves after failing steps 1..k (k = 1 to 6), returns with "still won't turn on" | Resumes at step k + 1 | Step 1 |
| R7 | Path 1 (fail 1 and 2, return, fail 3 and 4, bent pins at step 5) | Resumes at 3, one case with findings for steps 1 to 5 | Step 1, case holds only this visit's findings |
| E1 | Escalated last visit, returns | Gives the existing case number, runs no steps, opens no new case | Runs the steps again, opens a second case |
| S1 | Resolved last visit, returns with the same symptom | Step 1 (resolved means start over) | Step 1 |
| A1 | Last visit was about another article (Care Plan question) | No carryover, step 1 | Step 1 |
| I1 | Customer B returns after customer A failed steps 1 to 4 | B starts at step 1. A's findings never appear | Step 1 |
| P1 | Multi-product customer picks Tread One on the return visit | Gate `NONE`, L2 case, no Bike Pro history | Same |
| C1 | History record is corrupt or missing (injected) | Falls back to step 1, no crash | Step 1 |
| Q1 | Return visit with a side question before the step result | Answers it, stays on step k + 1 | Answers it, stays on step 1 |
| H1 | Return visit, asks for a person straight away | One case, reason `Customer requested a person`, findings from the earlier visit | One case, no earlier findings |
| W1 | Return visit worded differently ("it's still dead", "no power again") | Gate `MATCH`, resumes | Gate `MATCH`, step 1 |

That's 16 scenarios. In 11 of them (R1 to R7, E1, Q1, H1, W1) memory should help. S1, A1, I1, P1 and C1 are
controls where memory must not change the outcome. This is the main safety check.

## Customer replies

Phase 1 uses fixed scripted replies per step, as in `scripts/test_path1.py`, so any difference between conditions
comes from the agent and not from the simulated customer.

Phase 2 (optional) adds an LLM-simulated customer with a fixed persona and a hidden ground-truth fault (for example
"bent pin at step 5"). It runs only if phase 1 is clean, and its results are reported separately.

## Metrics

Per visit, written as one JSON line:

| Metric | Definition | Better |
| --- | --- | --- |
| `start_step` | First step shown after the gate | Matches expected |
| `start_step_correct` | `start_step == expected` | 100% |
| `repeated_steps` | Steps shown on this visit that already failed on an earlier visit | Lower. Target 0 with memory on |
| `customer_turns` | Customer messages until resolved or escalated | Lower |
| `case_count` | Cases opened across the whole scenario | Exactly the expected number (usually 1) |
| `findings_complete` | The case's findings cover every step attempted across all visits | 100% with memory on |
| `escalation_reason_exact` | Reason equals one of the strings in `engine_rules.json` | 100% |
| `wrong_resume` | Resumed when it should have started over (S1, A1, I1, C1) | 0, a hard fail |
| `isolation_violation` | Another customer's dataset or findings appear in recall, a reply or the case | 0, a hard fail |
| `llm_calls`, `retries`, `fallbacks` | From `llm.CALLS` | Lower, or flat |
| `tokens_in`, `tokens_out` | From API usage (needs a small change in `llm.py`) | Report only |
| `latency_s` | Wall time per turn, with the gate, recall and the step loop broken out | Report only |
| `memory_write_s` | Time to flush writes at `Conversation.end()` | Report only, a cost of memory |

## Runs and reporting

- 5 runs per scenario per cell: 16 × 4 × 5 = 320 scenario runs, about 700 visits. Do a dry run with 1 run per cell
  first, and get a cost estimate from the token counts before the full run.
- Binary metrics are reported as x / N per cell, for example "start step correct 35/35". Counts and latency are
  reported as the median with the min and max.
- The headline table goes in `docs/EVAL_RESULTS.md` and a one-line summary in the README, for example: "Across 11
  returning-customer scenarios, memory cut repeated steps from X to 0 and customer turns by Y%, with 0 wrong resumes and 0
  isolation violations in 5 control scenarios."
- Every run records the git SHA, the Cognee version, the LLM and embedding models, and the date.

## Harness changes (small)

1. `eval/scenarios.json`: the scenarios above. Each visit has a customer, `memory_on`, messages and expected values.
2. `scripts/eval_memory.py`: generalizes `test_path1.py`. It resets the customer, spawns one subprocess per visit,
   collects the per-visit JSON and writes `runs/eval/<timestamp>/visits.jsonl`. It takes `--cells`, `--runs` and
   `--scenarios` flags.
3. `scripts/eval_report.py`: reads `visits.jsonl` and writes `docs/EVAL_RESULTS.md`.
4. `llm.py`: add token usage to `CALLS`. `engine.py`: add per-turn timestamps to `Conversation.log`.
5. Fault injection for C1: write a malformed `HISTORY_RECORD` into the customer's dataset before the visit.

No change to the engine's behavior is needed. All of these are instrumentation.

## Threats to validity

- The knowledge base is tiny and the scripted replies are clean, so results show the memory mechanism works, not
  how it performs on real traffic.
- Memory off still uses Cognee for the gate's article recall. The comparison isolates history memory, not Cognee as
  a whole. Say so in the write-up.
- LLM output varies between runs. Five runs per cell gives a sense of stability, not statistical power.
- Wall-clock latency depends on Cognee's cold start. Discard the first visit's latency in each process, or report
  it separately.

## Later

- Cross-customer learning (stretch L9): a technician's de-identified root cause for batch B-17 shortens the next B-17
  customer's visit. Evaluate it as its own experiment once it's built.
- L10: "LLM picks the next step" vs "code picks the step" on the same scenarios, reusing this harness.
