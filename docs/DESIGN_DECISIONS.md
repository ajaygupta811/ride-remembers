# Design decisions

The locked decisions behind Ride Remembers. Project-level decisions about publishing and content provenance are in
[`plans/PHASE0_DECISIONS.md`](../plans/PHASE0_DECISIONS.md).

All products, articles and people in the demo are fictional. Ridewell, the Bike Pro, the Bike Classic and the
Tread One are not real.

## Goal

A support agent for the Ridewell Bike Pro that remembers each member across conversations. A member who tried two
fixes yesterday and comes back today picks up where they left off, and the support case ends up with the whole
history, not half of it. The second conversation should be better than the first.

## Scope

| Path | What it shows | Status |
| --- | --- | --- |
| **1. Returning member** | Alex (CUST-1042): "My Bike Pro won't turn on". Steps 1 and 2 fail and Alex leaves. In a fresh session: "My Bike Pro still won't turn on". The agent resumes at step 3 and ends in one case with the step history from both visits | **Core** |
| **2. B-17 learning** | A technician closes Alex's case with root cause "adapter batch B-17" and writes a de-identified learning to `past_cases`. Jordan (CUST-1043, also on B-17) reports that step 1 failed and is escalated straight away | **Stretch, not started** |

Out of scope: account status, parts orders, policy exceptions beyond escalating them, graph visualization.

## Locked decisions

| # | Decision |
| --- | --- |
| L1 | **Code owns the flow.** Memory supplies facts; code decides the order, limits, exits, the restart step and the escalation strings. The LLM only classifies (intent, step outcome) and writes wording |
| L2 | **Intent gate first, every visit.** Search text = the member's product + message (e.g. "Bike Pro: my Bike Pro still won't turn on"). Recall up to 3 candidate articles from `support_kb` (with their `Intent:` lines), make one LLM call, and get exactly one line back: `MATCH|<article>`, `CLARIFY|<hint>`, `NONE` or `EXCEPTION|<article>`. Code rejects any article name that isn't in the KB registry: the LLM can pick an article but can't invent one |
| L3 | **Resume after the gate.** On `MATCH`, code reads the member's history record for that article: `open` resumes at the last failed step + 1; `escalated` gives the existing case number and runs no steps; `resolved` or no record starts at step 1 |
| L4 | **One distinct article per intent.** Demo and test prompts always name the symptom. No vague-message heuristics |
| L5 | **Steps one at a time** from `data/spec/steps.json` (7 steps). The LLM sees only the current step. A step that says to contact support ends in a case |
| L6 | **Append-only step attempts.** Code appends `Step N: <finding>, <outcome>` with a validated outcome (`resolved`, `failed`, `support`). The LLM never rewrites history |
| L7 | **Limits:** turn limit 21 (3 per step); clarify limit 2, then escalate; one case per conversation. Escalation reasons are exactly the strings in `data/spec/engine_rules.json` |
| L8 | **Memory isolation:** each member has a private `member_<id>` dataset; every recall is scoped to `[member_<id>, support_kb, past_cases]`. Technician learnings go to `past_cases` de-identified |
| L9 | **B-17 rule (stretch):** a recalled learning (batch B-17, adapter, fails at step 1) is applied in code. When a member on B-17 reports that step 1 failed, escalate with reason `Known issue on adapter batch B-17`. Step 1 is never skipped |
| L10 | **Experiment (planned):** "the LLM picks the next step" vs "code picks the step" on 5 scripted return visits |

## Validation in code, not in the model

Each LLM output is checked before it changes anything:

- **Gate verdict:** one line, one of four shapes; the article name must exist in the registry, otherwise `INVALID`.
- **Step outcome:** only `resolved`, `failed` or `support` is recorded; anything else re-asks the step. `support` is
  only accepted on a step that has a support exit condition.
- **Agentic tool call:** exactly one call, an allowed tool, the exact argument schema, a short one-line finding, no
  links or phone numbers. An invalid call is retried once with the error, then replaced by a fixed reply.
- **Escalation case:** the 8-key description is built by code from the conversation state; no LLM writes any of it.

## Data model

History record, one per member per article, stored as append-only versions in `member_<id>`:

```json
{
  "article": "BikePro-No-Power-Guided",
  "status": "open | resolved | escalated | no_match",
  "last_step": 2,
  "attempts": ["Step 1: light solid, failed", "Step 2: reseated cable, failed"],
  "case": null
}
```

Restart step = last `failed` step + 1, computed in code from `attempts`. If the record is missing or invalid, start
at 1. The latest version wins.

## Inputs

- `data/spec/`: `steps.json`, `engine_rules.json`, `case_schema.json`, `members.json`, the three `kb/*.md` articles
  and the members' own past cases (`cases/member_case_*.md`).
- `data/kb/`: the power adapter article (KB-104). `data/cases/`: de-identified shared past cases.
- The JSON files are configuration, not memory, and are never loaded into Cognee.

## Acceptance tests

1. **Gate:** "My Bike Pro won't turn on" gives `MATCH` on the Bike Pro guided article, 3 of 3.
2. **Path 1:** after a fresh process, the return visit starts at step 3, and the case JSON has the 8 keys with
   findings from both visits.
3. **Memory off vs on:** with memory off the same message starts at step 1; with memory on it starts at step 3.
4. **Stretch:** Jordan on B-17 escalates after step 1 with `Known issue on adapter batch B-17`.
