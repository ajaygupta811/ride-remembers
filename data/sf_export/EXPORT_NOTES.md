# Export notes: what changed vs the org

Built 2026-12-15 from a read-only retrieve and queries of the Agentforce POC org. Nothing in the org was changed. All people are synthetic demo members.

## Source of truth
- **Agent logic:** published, active Agent Script **v5** (`engine_rules.json`). v5 is based on v3, plus a first-name greeting, generic "Peloton product" wording and a softer citation style. It does **not** contain the v4 retriever-candidates experiment.
- **Flows:** the five active Flows (`flows.md`).
- **Articles:** the published Knowledge articles. Only 3 of the 10 POC articles are exported.

## Deliberate changes
| Item | Org | Export | Why |
|---|---|---|---|
| Article text | Full HTML article body | Condensed and paraphrased Markdown, with the sample-content disclaimer | Public repo; not official content |
| Article ids | Salesforce record ids | `SF-KB-1..3` labels; guided article keeps its URL name | No record ids in public |
| Phone hours, voltage specs, related-article and source links | In article bodies | Dropped | Not needed for the demo; the agent never gives contacts or links |
| Guided Bike+ steps | **7 steps** in the live article | **7 steps** in `steps.json` and `kb_bikeplus_no_power_guided.md` | Matches the org. **Decided (Ajay, 2026-12-15): Phase 3 uses these 7 steps.** The kit's 5-step article is not used (see below) |
| `support_exit_condition` | Implicit in the step text | Written out per step | The engine needs it explicitly |
| Case notes | 3 seeded cases, notes held as source-labelled case comments | 3 notes in the kit format, prefixed `sf_` | Kit format |
| Adapter batch | Not in the org | `B-17` on both members and their cases (synthetic) | Needed for the learning demo |
| Member product | "Peloton Bike+" | "Bike+" | Matches the kit |
| Escalation Case | Real case numbers and record links | Placeholder values in `case_schema.json` | No record data in public |

## Watch in Phase 3
1. **Decided: use the org's 7 steps** (Ajay, 2026-12-15). The step engine reads `steps.json`, and `peloton_kb` loads `kb_bikeplus_no_power_guided.md`. **Do not load the kit's `data/kb/kb_bikeplus_no_power.md`**: two step lists in memory would let recall mix them. The kit files below assume 5 steps. Change them when copying them in:

   | Kit file | Says (5-step) | Change to (org 7-step) |
   |---|---|---|
   | `02_CLAUDE_CODE_PROMPTS.md` Prompt 3 | "step 6 does not exist" → escalate | "step 8 does not exist" (escalation_reason "Still no power after all guided steps") |
   | `02_CLAUDE_CODE_PROMPTS.md` Prompt 6 test | "Jordan → full 5 steps" | "full 7 steps" |
   | `03_DEMO_SCRIPT.md` 1:15–1:40 | "Fail 3, 4, 5. Case opens with all 5 findings" | "Fail 3 to 7, case opens with all 7 findings." That is 5 live failures in 25 s. Either rehearse it fast, or exit early: step 5 (base connector bent) or step 7 (always contact support) escalates with fewer findings |
   | `data/cases/case_00001021.md` | "Step 3 support (bent pin found on base connector)" | "Steps 1 to 4 failed, Step 5 support (bent pin found on base connector)" |
   | `data/cases/case_00001024.md` | "Steps 1 to 4 failed. Step 5 (direct USB-C test)…" | "Steps 1 to 6 failed. Step 7 (direct touchscreen test): the screen powered on with the adapter cable plugged straight in" |
   | `ontology/peloton_support.owl` | 5 step individuals (`Step1_WhiteAdapterLED` … `Step5_DirectUSBCTest`) | 7 individuals named after `steps.json` (`Step1_AdapterLightOutlet`, `Step2_TouchscreenUSBC`, `Step3_BrakeShroudUSBC`, `Step4_InnerFrameUSBC`, `Step5_BaseConnector`, `Step6_PowerCycleBrakeCalibration`, `Step7_DirectTouchscreenTest`). Re-check it parses with rdflib |
   | `01_BUILD_PLAN.md`, `03_DEMO_SCRIPT.md` pitch | "a full five-step run was 13 model calls" | Keep as-is: it is true of the POC test (Scenario 3 ran 5 steps on the earlier article). Don't say 7. The 7-step call count was never measured |

   Unchanged: the "quit after step 2, restart at step 3" test, and B-17 "escalates after step 1" (step 1 is still the adapter light check).
2. **Duplicate case.** The kit's `data/cases/case_00001028.md` and this pack's `sf_case_00001028.md` are the same org case. Load one.
3. **Escalation strings.** `engine_rules.json` lists 8 exact `escalation_reason` strings (L1 to L8). Reuse them verbatim.
4. **Case numbers** 00001026 to 00001028 are seeded demo records, not record ids.
