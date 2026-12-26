# Ride Remembers

A support agent that remembers where each customer left off, so a returning customer never repeats a fix they
already tried.

Built in Python on OpenAI models, with [Cognee](https://github.com/topoteretes/cognee) as the memory layer and a
Streamlit demo UI. Developed with Claude Code during a hackathon (see [How this was built](#how-this-was-built)).

The demo runs on a fictional fitness brand, Ridewell: a member whose Bike Pro won't power on works through a 7-step
guided fix.

## The problem

Guided troubleshooting agents usually forget everything between conversations. A customer who tried two fixes
yesterday and comes back today is walked through step 1 again. That costs time, frustrates the customer, and
leaves the support case with only half the history.

## What it does

| Visit | Memory off | Memory on |
| --- | --- | --- |
| 1. "My Bike Pro won't turn on" | Steps 1 and 2 fail, the customer leaves | Same |
| 2. "My Bike Pro still won't turn on" | Starts again at step 1 | "Welcome back", resumes at step 3 |
| Escalation | A case with this visit's findings only | One case with findings from both visits |

## How it works

```mermaid
flowchart LR
    A[Customer message] --> B[Intent gate<br/>LLM picks one article<br/>code validates it]
    B -->|MATCH, guided| C[Read history<br/>Cognee, this customer only]
    C --> D[Restart step<br/>code: last failed + 1]
    D --> E[Step loop<br/>LLM classifies or picks a tool<br/>code applies it]
    E -->|fixed| F[Resolved]
    E -->|support / limits / human| G[One escalation case<br/>built by code]
    E --> H[(Append-only history<br/>written to Cognee)]
    B -->|CLARIFY / NONE / EXCEPTION| G
```

Design rules (full list in [`docs/DESIGN_DECISIONS.md`](docs/DESIGN_DECISIONS.md), L1 to L10):

- **Code owns the flow.** The LLM only classifies (intent, step outcome, which tool) and writes wording. Code decides
  the step order, limits, exits, the restart step, and the exact escalation reasons.
- **Intent gate first, every visit.** Recall up to 3 candidate articles, make one LLM call, and get one verdict line
  (`MATCH`, `CLARIFY`, `NONE` or `EXCEPTION`). Code rejects any article name that isn't in the knowledge base.
- **One step at a time.** The LLM sees only the current step. Results are appended (`Step N: <finding>, <outcome>`),
  never rewritten.
- **Scoped memory.** Each customer has a private Cognee dataset. Every recall is limited to
  `[customer, knowledge base, de-identified past cases]`, and `scoped_recall()` refuses anything else.
- **Two step-loop modes.** `scripted`: one classification call per turn. `agentic` (default): the LLM picks one tool
  (`record_result`, `ask_member`, `answer_side_question`, `request_human`). Code validates the call, retries once,
  then falls back to a fixed reply.

### Memory model

One history record per customer per article, stored as append-only versions in the customer's dataset:

```json
{
  "article": "<guided article>",
  "status": "open | resolved | escalated | no_match",
  "last_step": 2,
  "attempts": ["Step 1: light solid, failed", "Step 2: reseated cable, failed"],
  "case": null
}
```

The latest version wins. `open` resumes at the last failed step + 1. `escalated` returns the existing case number
and runs no steps. `resolved`, or no record at all, starts at step 1.

## Quick start

Requirements: Python 3.11 to 3.14 (developed on 3.14 in GitHub Codespaces), and an OpenAI API key.

```bash
git clone https://github.com/ajaygupta811/ride-remembers.git
cd ride-remembers
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.lock     # pinned versions, see the file header (requirements.txt: latest)
cp .env.example .env        # then set LLM_API_KEY
python scripts/check_setup.py
```

Run the demo:

```bash
streamlit run app.py                         # http://localhost:8501
python cli.py --member CUST-1042             # terminal, memory on
python cli.py --member CUST-1042 --no-memory
```

The first start loads the knowledge base into Cognee (`.cognee_data/`, git-ignored). That takes several minutes
on the first run, and later runs reuse it. Only one process can open Cognee's graph database at a time, so don't run
the app, the CLI and the tests together. If you change the LLM or embedding model, delete `.cognee_data/` and reload.

## Tests

```bash
python -m pytest tests/                                  # offline, no API key or network
python scripts/test_gate.py                              # intent gate, 3 runs (real LLM)
python scripts/test_path1.py --mode agentic --runs 3     # returning customer, memory off vs on (real LLM)
python scripts/test_agentic_tools.py                     # side question and request-a-person (real LLM)
```

Results recorded on 2026-12-15 (small samples, real LLM). They were recorded with the demo's earlier content,
before the Ridewell rename, and the live tests haven't been re-run since:

| Test | Result |
| --- | --- |
| Intent gate picks the guided article | 3 of 3 |
| Return visit, memory off vs on | Starts at step 1 vs step 3 |
| Escalation case | One case, 8 keys, findings for steps 1 to 5 from both visits |
| Agentic mode, returning-customer path | 3 of 3, same outcomes as scripted, 0 fallbacks |
| Agentic tools (side question, request a person) | 3 of 3 each |
| LLM calls per visit | 3 on the first visit, 4 on the return visit, in both modes |

These are acceptance checks, not a benchmark. The planned memory-on vs off evaluation is in
[`docs/EVALUATION_PLAN.md`](docs/EVALUATION_PLAN.md).

## Project layout

```
ride_remembers/
  config.py   paths, static inputs, limits, Cognee storage
  kb.py       article registry and in-memory KB search
  gate.py     intent gate (one LLM call, validated verdict)
  memory.py   Cognee load, scoped recall, append-only history records
  engine.py   Conversation: gate, resume, step loop, limits, case creation
  agent.py    agentic step loop: tool schemas, validation, retry, fallback
  llm.py      LLM calls (Cognee LLMGateway and OpenAI tool calls), counted
app.py        Streamlit demo
cli.py        terminal demo, one run = one visit
scripts/      acceptance tests against the real LLM
tests/        offline unit tests
data/spec/    guided steps, rules, case schema, members, KB articles, members' past cases
data/kb/, data/cases/   power adapter article, de-identified shared past cases
ontology/     OWL ontology for the support domain
docs/         design decisions, evaluation plan, build log (docs/build-process/), presentation
```

## Limitations

- Small, hand-written knowledge base (4 articles, one guided 7-step article) and two synthetic customers.
- Agentic mode allows one tool per turn. A reply that mixes a result and a question gets the question answered and
  the step asked again.
- Cognee writes take about 18 s warm (about 50 s for the first write in a process). They run in the background and
  are flushed when a visit ends.
- Cases are JSON files in `runs/cases/`. There is no CRM or ticketing integration.
- Not started yet: cross-customer learning (a technician's de-identified root cause shortening the next customer's
  visit).

## How this was built

I designed the architecture and the locked decisions, wrote the build brief and the acceptance tests, and directed
the implementation in Claude Code. Sessions were recorded with Entire.
[`docs/build-process/STATE.md`](docs/build-process/STATE.md) is the running build log.

The same design (an intent gate validated in code, one step at a time, exact escalation reasons, one case per
conversation) can also be built on a CRM agent platform such as Salesforce Agentforce, with the memory layer
added alongside it.

## Data notice

Ridewell, its products (Bike Pro, Bike Classic, Tread One) and its Care Plan are fictional, as are all people and
cases. The support content is written for a demo. It isn't documentation from any manufacturer and must not be used
to service real equipment.

## License

[MIT](LICENSE)
