# Seed data (build history)

How the data was set up at the start of the hackathon, before any app code existed. Kept as a record of the build
process. The file names below are the current ones.

1. Create the repo, install the Entire GitHub App, and run `entire enable` (see [`CODESPACE_SETUP.md`](CODESPACE_SETUP.md)).
2. Copy `data/` and `ontology/` into the repo root.
3. Start Claude Code in the repo and ask it to read [`docs/DESIGN_DECISIONS.md`](../DESIGN_DECISIONS.md), create
   `STATE.md`, build Path 1 first, and run acceptance test 1 (the gate) before anything else.

| Folder | Contents |
| --- | --- |
| `data/spec/` | Guided steps, rules, case schema, members, three KB articles and the members' own past cases |
| `data/kb/` | The power adapter article (needed for the B-17 stretch goal) |
| `data/cases/` | De-identified shared past cases 00001021, 00001024 and 00001030 |
| `ontology/` | OWL ontology for the support domain |

The JSON files are configuration, not memory: they are never loaded into Cognee.
All people, products and cases are fictional.
