# Provenance review: what needs permission or a synthetic replacement

Reviewed 2026-12-20 on `main` at `6c27c4e`, plus every remote ref (branches, `refs/pull/*`, `refs/entire/checkpoints/*`).
This is a portfolio-readiness checklist, not legal advice. When in doubt, ask the owner of the source material.

## Summary

The Python code is your own work, built with help from Claude Code. Most of `data/sf_export/` is not. It was
exported from an Agentforce POC org (Agent Script v5, five Flows, a prompt template, Knowledge articles and seeded
cases) and still describes that org's design closely. The content is also branded as a real company (Peloton) and
paraphrases its support and warranty material.

Removing these files from `main` is not enough. The repo is public, and the same content is in:

- the commit history (`27ea4e5` onwards) and four remote branches,
- `refs/pull/1..4/head`, which GitHub keeps even after the branches are deleted,
- 14 `refs/entire/checkpoints/*` refs. Each holds full Claude Code session transcripts (`full.jsonl`,
  `transcript.jsonl`, `prompt.txt`, about 16 MB in total). They quote the export files, the org's design and your
  work email.

A scan of those transcripts found no OpenAI keys, Salesforce record IDs, org domains or access tokens. `LLM_API_KEY`
shows only as `REDACTED` or as an empty placeholder. So the risk is confidential design and third-party content, not
leaked secrets.

## Inventory

Risk: **High** = get written permission or replace before the repo is shown to employers. **Medium** = replace or
reword. **Low** = keep, maybe reword.

| Path | Origin | What it reveals | Risk | Recommended action |
| --- | --- | --- | --- | --- |
| `data/sf_export/engine_rules.json` | Copied from the published Agent Script v5 of `Peloton_Servicing_Agent` | The agent's limits, router choices, 12 leaves with exact escalation strings, global rules | **High** | Replace with `data/spec/engine_rules.json`, written from scratch for the fictional brand. Keep the patterns (turn limit, clarify limit, one case), drop the org name, version history and router list |
| `data/sf_export/flows.md` | Plain-language summary of the 5 active Flows and the `Resolve_Issue` prompt template | Flow names, inputs and outputs, and how the org validates and builds cases | **High** | Delete. Move the generic design ideas into `docs/ARCHITECTURE.md` in your own words ("code re-checks the article the LLM picks"), with no Flow names |
| `data/sf_export/case_schema.json` | `Create_Escalation_Case` Description format | The org's case fields and its 8-key Description JSON | **High** | Rewrite as `data/spec/case_schema.json` for the demo. The 8-key idea can stay, with neutral key names |
| `data/sf_export/EXPORT_NOTES.md` | Notes on the org export | That this is a "read-only retrieve" of a POC org, v3/v4/v5 history, "3 of the 10 POC articles" | **High** | Delete. Its build-time decisions now live in the code and in `STATE.md` |
| `data/sf_export/BUILD_BRIEF.md` | Build brief for Claude Code | Refers to "the POC", and a POC test result ("13 model calls") | **Medium** | Keep a cleaned copy as `docs/DESIGN_DECISIONS.md` (L1 to L10 are good portfolio material). Remove POC references and the POC metric |
| `data/sf_export/steps.json`, `kb/kb_bikeplus_no_power_guided.md` | "Steps from the live guided article (7 steps)" in the org. These appear to follow the brand's public support article | Customer knowledge content plus third-party product details (port layout, error code `X0101`) | **High** | Write a new 7-step guide for a fictional bike. Keep the same shape (a support exit at steps 1, 5 and 7) so the tests still mean the same thing |
| `data/sf_export/kb/kb_bike_original_no_power.md` | Published org Knowledge article, paraphrased | Same as above | **High** | Replace with a fictional "Bike Classic" article |
| `data/sf_export/kb/kb_protection_plan.md` | Published org Knowledge article, paraphrased | Specific warranty and plan terms that read as a real company's policy | **High** | Replace with clearly fictional terms. A public demo should not state a real company's warranty policy |
| `data/sf_export/cases/sf_case_0000102{6,7,8}.md` | Seeded demo records in the org (synthetic people) | Org case numbers and the seeded data design | **Medium** | Regenerate with new numbers and wording |
| `data/sf_export/members.json` | Synthetic members based on the org's seeded contacts | Names, serial format, batch `B-17` | **Low** | Keep the people synthetic. Change the serial prefix (`PRX1-`) and the brand |
| `data/kb/kb_power_adapter_and_warranty.md`, `data/cases/case_00001021/24/30.md`, `ontology/peloton_support.owl` | Hackathon kit | Brand name, sample content | **Medium** | Confirm who wrote the kit and what its terms allow. Rebrand either way (`peloton_support.owl` → `bike_support.owl`, new namespace) |
| Dataset and article names in code (`peloton_kb`, `Peloton-BikePlus-...`, `Peloton_Bike_Plus`) | Code | Brand | **Medium** | Rename (see the mapping below). Tests and STATE.md change with it |
| Comments that name org artifacts (`Get_Issue_Path`, `Record_Step_Result`, `Agent Script style`, "as in the org") in `kb.py`, `gate.py`, `agent.py`, `engine.py` | Code | That the code mirrors a specific org build | **Low** | Reword as the design rule itself, for example "the gate's article choice is re-checked in code" |
| `SEED_README.md`, `CODESPACE_SETUP.md`, `STATE.md` | Build process | POC export, Entire and Claude Code workflow | **Low** | Move to `docs/build-process/`. Keep them: they show an honest, structured AI-assisted workflow. Remove POC wording |
| `docs/presentation.pdf` | Hackathon slides | "Bike+" product wording, a CRM-record framing | **Low** | Re-export after the rebrand |
| `.claude/settings.json`, `.entire/settings.json` | Tooling | Entire hooks. `.entire` stores session checkpoints as git refs, and they were pushed | **Medium** | Keep the hooks if you want, but stop pushing checkpoint refs to a public repo (or point checkpoints at a private mirror) |
| Commit message of `27ea4e5` ("Seed data from the Agentforce POC export…") | History | Origin of the data | **Medium** | Goes away with a clean-history repo (Option A below) |

## Suggested synthetic mapping

Pick any neutral, made-up brand that doesn't match a real fitness company. The mapping below uses "Ridewell" as an example.

| Current | Replacement |
| --- | --- |
| Peloton, Bike+, Bike (original), Tread | Ridewell, Ridewell Bike Pro, Ridewell Bike Classic, Ridewell Tread |
| `peloton_kb` | `support_kb` |
| `Peloton-BikePlus-No-Power-Troubleshooting` | `BikePro-No-Power-Guided` |
| `Peloton_Bike_Plus` (product_type) | `Bike_Pro` |
| `SF-KB-1..3`, `KB-103` | `KB-101..104` |
| Error `X0101`, "middle port", "brake shroud" | Generic: "error E-12", "power port", "flywheel cover" |
| `PRX1-` serials | `RW-` |
| Case numbers 00001021 to 00001030 | Keep the format with new numbers, e.g. `CS-2001..` |

Write the replacement content yourself (or with an LLM). Don't paraphrase the existing files line by line.

## Two ways forward

**Option A, recommended: synthetic replacement plus a clean public repo.**
1. Replace the High and Medium items locally on a branch, then re-run the gate, Path 1 and agentic tests with the new data.
2. Publish the cleaned tree as a new repo with fresh history (or one squashed commit), with no `refs/entire/*`.
3. Make the current repo private or archive it. Deleting branches won't remove `refs/pull/*` or old commits
   from a public repo. Only GitHub Support can purge cached views of those.

**Option B: get permission and keep the content.** Ask the POC org owner in writing (the customer, and your employer or
Salesforce if the POC was run under that engagement) whether the agent design and content may appear in a public
portfolio repo. Even with a yes, rebranding is still safer than publishing under a real company's name.

Option A doesn't depend on anyone else's answer and costs about half a day. Every step in both options that changes
GitHub (new repo, visibility, deleting refs) needs your go-ahead first.

## Open questions for Ajay

1. Who owns the POC org and its content (the customer, your employer, or Salesforce)? Is any of it under an NDA or SOW?
2. Who wrote the hackathon kit (`hackathon-kit/*`, the KB-103 article, the kit cases and the ontology)?
3. Are you OK with Option A (new clean repo, old one made private or archived)?
