# Ride Remembers seed

Data to copy into the hackathon repo **after** it is cloned and `entire enable` has run. Everything here is
synthetic or condensed sample content; no Salesforce record Ids, emails or org addresses (scan run).

## Use

1. Create the public repo from the organizers' starter on GitHub, install the Entire GitHub App, then follow
   Step 0 of `hackathon-kit/02_CLAUDE_CODE_PROMPTS.md` up to `entire status`.
2. Copy this folder's `data/` and `ontology/` into the repo root (keep the starter's own files).
3. Start Claude Code in the repo and paste:

   > Read `data/sf_export/BUILD_BRIEF.md` and `data/sf_export/EXPORT_NOTES.md`, then create `STATE.md`. Build Path 1
   > first and run acceptance test 1 (the gate) before anything else. Don't re-debate the locked decisions.

## What is here, and what was left out on purpose

| Folder | Contents |
| --- | --- |
| `data/sf_export/` | Export pack from the Agentforce POC (v5) plus `BUILD_BRIEF.md`. kb files carry `Intent:` lines |
| `data/kb/` | Kit's adapter batch article (needed for B-17), with an `Intent:` line |
| `data/cases/` | Kit cases 00001021 and 00001024 (rewritten for the 7-step article) and 00001030 |
| `ontology/` | Kit ontology, still 5 step individuals: rename to the 7 in `steps.json` |

Left out: the kit's 5-step `kb_bikeplus_no_power.md` and `kb_bike_no_power.md` (duplicates of the exported articles,
one article per intent), its `case_00001028.md` (same case as `sf_case_00001028.md`), and its `members.json` (the
export's has first names).

`BUILD_BRIEF.md`, `EXPORT_NOTES.md`, `flows.md` and the JSON files are build docs, not memory: don't load them into
Cognee when `load` walks `data/`.
