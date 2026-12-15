# Ride Remembers: build brief

Read this first in every build session, then `STATE.md`. It supersedes the planning doc's D1 to D10 where they differ.
Sample content condensed for a hackathon demo. Not official Peloton content.

## Goal

A Bike+ support agent that remembers a member across conversations. Pitch: "The POC made one conversation reliable.
Ride Remembers makes the second conversation better than the first."

## Scope

| Path | What it shows | Status |
| --- | --- | --- |
| **1. Returning member** | Alex (CUST-1042): "My Bike+ won't turn on". Steps 1 and 2 fail and Alex leaves. A fresh app session: "My Bike+ still won't turn on". The agent resumes at step 3 and ends in one case holding the step history from both visits | **Core, never cut** |
| **2. B-17 learning** | A technician closes Alex's case with root cause "adapter batch B-17" and writes a de-identified learning to `past_cases`, then `improve` runs. Jordan (CUST-1043, also B-17) reports step 1 failed and is escalated straight away | **Stretch:** start only if Path 1 passes end to end by 2:30 PT |

Cut: account status, parts orders, exception requests, the MCP server, graph visualization, every open POC issue.

## Locked decisions

| # | Decision |
| --- | --- |
| L1 | **Code owns the flow.** Memory supplies facts; code decides order, limits, exits, the restart step and escalation strings. The LLM only classifies (intent, step outcome) and writes wording |
| L2 | **Intent gate first, every visit.** Search text = member's product + message (e.g. "Bike+: my Bike+ still won't turn on"). Recall up to 3 candidate articles from `peloton_kb` (with their `Intent:` lines), make one LLM call, and get exactly one line: `MATCH|<article>`, `CLARIFY|<hint>`, `NONE` or `EXCEPTION|<article>`. Code rejects any article name that isn't in the KB |
| L3 | **Resume after the gate.** On `MATCH`, code reads the member's history record for that article: `open` resumes at last failed step + 1; `escalated` gives the existing case number, no steps; `resolved` or no record starts at step 1 |
| L4 | **No vague-intent testing, permanently.** One distinct article per intent. Demo and test prompts always name the symptom. Never build vague-message fixes |
| L5 | **Steps one at a time** from `steps.json` (7 steps). The LLM sees only the current step. A step that says to contact support ends in a case |
| L6 | **Append-only step attempts.** Code appends `Step N: <finding>` with the validated outcome (`resolved`, `failed`, `support`). The LLM never rewrites history |
| L7 | **Limits:** turn limit 21 (3 per step); clarify limit 2, then escalate; one case per conversation. Escalation reasons are exactly the strings in `engine_rules.json` |
| L8 | **Memory isolation:** `member_<id>` private dataset; every recall is scoped to `[member_<id>, peloton_kb, past_cases]`. Technician learnings go to `past_cases` de-identified |
| L9 | **B-17 rule (stretch):** a recalled learning (batch B-17, adapter, fails at step 1) is applied in code. When a member on B-17 reports step 1 failed, escalate with reason `Known issue on adapter batch B-17`. Step 1 is never skipped |
| L10 | **D10 experiment, small:** "LLM picks the next step" vs "code picks the step" on 5 scripted return visits, one run each, numbers in `docs/DECISIONS.md` |

## Data model

History record, one per member per article, stored in `member_<id>`:

```json
{
  "article": "Peloton-BikePlus-No-Power-Troubleshooting",
  "status": "open | resolved | escalated | no_match",
  "last_step": 2,
  "attempts": ["Step 1: light solid, failed", "Step 2: reseated cable, failed"],
  "case": null
}
```

Restart step = last `failed` step + 1, computed in code from `attempts`. If the record is missing or invalid, start at 1.

## Inputs (from `data/sf_export/`)

- `steps.json`, `engine_rules.json`, `case_schema.json`, `flows.md`, `members.json`, `kb/*.md`, `cases/*.md`.
- `Intent:` lines are already in the kb files (done in the seed). For reference:
  - Bike+ guided: Bike+ won't turn on; Bike+ touchscreen won't power on; white light on the Bike+ power adapter is off or blinking; Bike+ base power connector has bent or loose pins; Bike+ brake doesn't hum or move after a power cycle; error X0101 during the Bike+ direct touchscreen test
  - Original Bike: Original Bike won't turn on; Original Bike touchscreen won't power on; green light on the Bike power adapter is off; no light on the sensor board behind the flywheel; Original Bike monitor cable worn or damaged
  - Protection Plan: is power surge damage covered?; is accidental damage like drops or spills covered?; how long is the Bike or Bike+ warranty?; how long does the Protection Plan extend coverage?; is there a deductible or claim limit?; how do I file a warranty claim?
- Don't load the kit's 5-step `kb_bikeplus_no_power.md`. Load only one copy of case 00001028. Kit files that say 5 steps need the changes listed in `EXPORT_NOTES.md`.

## Acceptance tests

1. **Gate:** "My Bike+ won't turn on" gives `MATCH` on the Bike+ guided article, 3 of 3.
2. **Path 1:** after a fresh process, the return visit starts at step 3, and the case JSON has the 8 keys with findings from both visits.
3. **Memory off vs on:** with memory off the same message starts at step 1; with memory on it starts at step 3.
4. **Stretch:** Jordan on B-17 escalates after step 1 with `Known issue on adapter batch B-17` (was 7 steps before the learning).

## Kit differences (7-step article)

- `03_DEMO_SCRIPT.md` says the return visit resumes at "the base connector": on the 7-step article step 3 is the **brake shroud USB-C cable**; the base connector is step 5. Fix the script line.
- Kit text that says "5 steps" or "step 6 does not exist": see `EXPORT_NOTES.md`. Keep "a full five-step run was 13 model calls" (true of the POC test).
- `ontology/peloton_support.owl` still has 5 step individuals; rename to the 7 in `steps.json` and re-check it parses.

## Sessions

Keep `STATE.md` (phase, what passes, next step) updated at each milestone. A session that compacts, or a new one, resumes from this brief plus `STATE.md`.
