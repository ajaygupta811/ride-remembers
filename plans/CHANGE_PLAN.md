# Change plan: make Ride Remembers safe and ready for a public portfolio

- **Planned at:** branch `portfolio-readiness`, commit `0edf45a` (based on `main` at `6c27c4e`), 2026-12-21
- **Owner:** Ajay. Any executor (a person or a coding agent) can follow the steps.
- **Background:** `docs/PROVENANCE_REVIEW.md` (the file-by-file review), `docs/EVALUATION_PLAN.md` (the memory evaluation)
- **Total effort:** about 1 to 1.5 days, plus waiting time for Phase 0 answers

## Goal

When this plan is done:

1. The repo has no real company's brand, product names or policy terms, and no POC org names (Flows, Agent
   Script, record ids). Content that came from the POC export is kept with the names swapped, since Ajay owns it
   (Phase 0, D1 in `PHASE0_DECISIONS.md`). Everything left is code Ajay wrote (with Claude Code) plus clearly
   fictional demo content.
2. The demo works the same way. A returning customer resumes at step 3 with memory on and at step 1 with memory off,
   and the escalation case holds the findings from both visits.
3. The public GitHub history has none of the removed material. That means a new repo with fresh history; the
   current repo becomes private or archived.
4. A new reader can clone, set up and run the demo from the README alone.

## Ground rules for whoever executes this

- Work on a local branch. **Don't push, open PRs, create repos, or change visibility** until Phase 6, and only after
  Ajay approves each of those steps.
- Write the new demo content from scratch. Don't paraphrase the existing article or step files line by line.
- Keep the behavior the tests depend on (listed under "Properties to keep" in Phase 2).
- Never put `.env` contents or API keys in a file, commit, log or message.
- **STOP and ask Ajay** if any of these happen:
  - a Phase 0 answer changes the approach (for example, the owner gives written permission to keep the content),
  - a live acceptance test fails after the change when it passed before it,
  - the brand scan in Phase 5 still finds matches you can't explain.

## Commands

| Purpose | Command | Expected on success |
| --- | --- | --- |
| Install | `python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt` | exit 0 |
| Setup check (no API calls) | `python scripts/check_setup.py` | `Setup OK.` (needs `.env`) |
| Offline tests | `python -m pytest -q tests` | `34 passed` (more after Phase 3) |
| Gate test (live LLM) | `python scripts/test_gate.py` | 3/3 MATCH on the guided article |
| Returning-customer test (live) | `python scripts/test_path1.py --mode agentic --runs 3` | `PATH 1 [agentic]: 3/3 PASS` |
| Scripted mode (live) | `python scripts/test_path1.py --mode scripted` | `1/1 PASS` |
| Agentic tools (live) | `python scripts/test_agentic_tools.py` | 3/3 for each tool |
| Brand scan | see Phase 5 | no output |

Only one process can open Cognee at a time, so run the live tests one after another. Close the Streamlit app and the CLI
first.

---

## Phase 0: decisions (Ajay, before any work)

| # | Question | Why it matters | Default if unanswered |
| --- | --- | --- | --- |
| D1 | Who owns the POC org and its content (the customer, your employer, or Salesforce)? Is it under an NDA or SOW? | Decides whether anything from the export can stay | Assume none of it can stay |
| D2 | Who wrote the hackathon kit (the KB-103 article, cases 00001021/24/30, the ontology)? | Decides whether those files only need a rebrand or a full rewrite | Rebrand and rewrite them |
| D3 | Fictional brand name | Used everywhere in Phase 2 and 3 | "Ridewell" (check that it isn't a real fitness brand before you use it) |
| D4 | New repo name and the old repo's fate (private or archived) | Phase 6 | New repo `ride-remembers`, old one renamed `ride-remembers-hackathon` and made private |
| D5 | Keep publishing Entire session checkpoints? | They are full Claude Code transcripts | Keep Entire locally, don't push its refs to the public repo |
| D6 | Can the README mention the Agentforce POC as background ("inspired by an Agentforce POC I worked on")? | Interview story vs confidentiality | Mention it only in general terms, with no customer name or design details |

Also settle one fact before interviews: your notes say the retail POC's guided troubleshooting was built without
Agent Script, but `engine_rules.json` says its rules come from Agent Script v5. If these are the same POC, decide which
is true and describe it the same way everywhere.

## Phase 1: baseline (about 30 minutes)

Record how the demo behaves today, so Phase 5 can show nothing changed.

1. In the Codespace, with a working `.env`, run every live test from the Commands table. Save the output to
   `runs/baseline-<date>.txt` (git-ignored).
   **Verify:** the results match `STATE.md` (gate 3/3, Path 1 3/3 agentic, tools 3/3).
2. Run `pip freeze > requirements.lock` and keep the file for the commit in Phase 4.
   **Verify:** `cognee==` appears in `requirements.lock`.
3. Write down the LLM model and the embedding model from `.env` (names only, never the key).

**STOP** if the baseline already fails. Fix or record that first, otherwise Phase 5 can't tell what caused a failure.

## Phase 2: write the replacement demo content (about half a day)

Make a new folder, `data/spec/`, to replace `data/sf_export/`. The path is fixed in `config.py` (`SF = DATA / "sf_export"`)
and changes in Phase 3.

### Name mapping

| Current | New (with D3 = Ridewell) |
| --- | --- |
| Peloton | Ridewell |
| Bike+ | Bike Pro |
| Bike (original) | Bike Classic |
| Tread | Tread One |
| `peloton_kb` (dataset) | `support_kb` |
| `Peloton-BikePlus-No-Power-Troubleshooting` | `BikePro-No-Power-Guided` |
| `Peloton-Bike-Original-No-Power` | `BikeClassic-No-Power` |
| `Peloton-Protection-Plan-Coverage` | `Care-Plan-Coverage` |
| `Peloton-BikePlus-Power-Adapter-Replacement` | `BikePro-Power-Adapter-Replacement` |
| `SF-KB-1`, `SF-KB-2`, `SF-KB-3`, `KB-103` | `KB-101`, `KB-102`, `KB-103`, `KB-104` |
| `Peloton_Bike_Plus` (product_type) | `Bike_Pro` |
| Protection Plan | Care Plan |
| Error `X0101`, "middle port", "brake shroud" | "error E-12", "power port", "flywheel cover" |
| Serial `PRX1-` | `RW-` |
| `sf_case_0000102{6,7,8}.md` | `member_case_0000102{6,7,8}.md` |
| Alex Rivera (CUST-1042), Jordan Lee (CUST-1043), batch B-17 | Keep. These are already synthetic |

### Properties to keep

The code and tests depend on these. Write the new content to match them exactly.

- **Guided steps** (`data/spec/steps.json`): exactly 7 steps, numbered 1 to 7, with keys `step_no`, `name`, `text` and
  `support_exit_condition`.
  - Steps 1, 5 and 7 have a support exit condition. All the others are `null`.
  - Step 1 is an adapter light or outlet check, so the B-17 stretch case ("fails at step 1") still makes sense.
  - Step 2 is a cable at the screen, and step 3 is a cable near the flywheel. `test_path1.py` replies are written for these.
  - Step 4 is an internal cable connection.
  - Step 5 is the base connector, and its support exit is "loose, bent or out of its socket". `test_path1.py` sends
    "a couple of the pins look bent".
  - Step 6 is a power cycle.
  - Step 7 is a direct power test whose exit is "always contact support".
- **Rules** (`data/spec/engine_rules.json`): keep only what the code reads. That's `limits.clarify_limit` (= 2) and
  `leaves[]` with `id` and `escalation_reason`. Keep the 8 escalation strings exactly as they are now (L1 to L8). They
  are generic wording and the tests check them. Leave out the `source` line, `routing.router_choices`,
  `branching_variables`, the v5 notes and `handoff_wording`, or rewrite them in your own words. Check first with
  `rg -n "engine_rules\(\)\[" ride_remembers` to see which keys the code reads.
- **Case format** (`data/spec/case_schema.json`): keep the 8 description keys in the same order (`test_path1.py` checks
  the order). Rewrite the note text, and drop the Salesforce field framing (`Origin: Web`, `Asset`) unless the code
  needs it. `engine.create_case` builds these keys itself, so the file is documentation.
- **KB articles**: 4 articles. Line 1 has the form `# <KB-id> · <Title>`. There's a `Source:` line, and an `Intent:` line
  with semicolon-separated intents. The guided article has `Guided: yes` and the other three `Guided: no`. Every file
  carries the disclaimer line. `kb._parse` relies on this header format.
  - `data/spec/kb/kb_bikepro_no_power_guided.md` (KB-101): the 7 steps as "## Step N (Name)" sections.
  - `data/spec/kb/kb_bikeclassic_no_power.md` (KB-102): 5 short steps for the other bike.
  - `data/spec/kb/kb_care_plan.md` (KB-103): clearly fictional terms (for example a 24-month base warranty and a 2-year
    extension). Include one exception-style rule so the `EXCEPTION` verdict can still happen.
  - `data/kb/kb_power_adapter_and_warranty.md` (KB-104): adapter batch codes like "B-17", no ordering in chat, and
    technicians record the batch code.
- **Shared past cases** (`data/cases/case_00001021.md`, `case_00001024.md`, `case_00001030.md`): de-identified
  (`Member: [redacted]`), with the same header format and new wording.
- **Member cases** (`data/spec/cases/member_case_0000102{6,7,8}.md`): each one has a `Member: CUST-104x` line.
  `memory.load` reads the member ID with `Member:\s*(CUST-\d+)`.
- **Members** (`data/spec/members.json`): same keys. Alex has `"products": ["Bike Pro", "Tread One"]`, and both members
  are on batch B-17. Keep the "Synthetic demo member" notes. `tests/test_data.py` checks them.
- **Ontology**: rename `ontology/peloton_support.owl` to `ontology/bike_support.owl`. Change the namespace to
  `http://example.org/bike-support#` and keep the 7 step individuals.

**Verify after Phase 2:** `python -c "import json,glob; [json.load(open(f)) for f in glob.glob('data/spec/*.json')]"`
exits 0, and the ontology parses: `python -c "import rdflib; print(len(rdflib.Graph().parse('ontology/bike_support.owl')))"`
prints about 98.

## Phase 3: code changes (about 2 hours)

Change only the files listed here. The engine's behavior must not change.

| File | Change |
| --- | --- |
| `ride_remembers/config.py` | `SF = DATA / "sf_export"` → `SPEC = DATA / "spec"`, and update the four readers. `KB_DATASET = "support_kb"`. Reword the docstring (no "sf_export") |
| `ride_remembers/kb.py` | Use the `ARTICLE_NAMES` keys and values from the mapping, and the new `KB_FILES` paths. Reword the docstring "the same way Get_Issue_Path re-checks the article record in the org" to "the gate's verdict is re-checked against this registry in code" |
| `ride_remembers/memory.py` | `MEMBER_CASE_FILES` → `(SPEC / "cases").glob("member_case_*.md")`. Update the import |
| `ride_remembers/gate.py` | Docstring: drop "as Get_Issue_Path does". Prompt example: "original Bike article for a Bike+" → "Bike Classic article for a Bike Pro" |
| `ride_remembers/agent.py` | Docstring: "Agent Script style" → "before/after checks around one LLM tool choice". Replace the `Bike+` wording in `TOOLS` and `SYSTEM` with the product name from `steps()["product"]`, so the brand lives only in the data |
| `ride_remembers/engine.py` | Comment on `OUTCOMES`: drop "Record_Step_Result". Docstring of `create_case`: drop "Create_Escalation_Case". `product_type()`: drop the `"Peloton_"` prefix (`"Bike Pro"` → `"Bike_Pro"`). Resolved reply (line 314): use the visit's product name instead of "Bike+" |
| `app.py`, `cli.py` | Check for any product or brand strings and update them. No logic changes |
| `scripts/test_gate.py`, `scripts/test_path1.py`, `scripts/test_agentic_tools.py` | Change the messages to the new product ("My Bike Pro won't turn on") and reword the step replies to match the new step text. Keep the meaning of each reply (failed, failed, bent pins) |
| `tests/test_data.py`, `tests/test_logic.py` | Update any brand-specific expectations. Add `test_no_brand_terms_in_data` (see Phase 5) |

Then delete `data/sf_export/` completely: `git rm -r data/sf_export`.

**Verify:** `python -m pytest -q tests` passes. `rg -n "sf_export|SF-KB|Peloton" ride_remembers scripts tests app.py cli.py`
prints nothing.

Because the dataset names changed, wipe Cognee's storage before the live tests: `rm -rf .cognee_data`. The next run
reloads it, which takes several minutes.

## Phase 4: docs and repo hygiene (about 1.5 hours)

1. **Design decisions**: rewrite `data/sf_export/BUILD_BRIEF.md` (now deleted) as `docs/DESIGN_DECISIONS.md`. Keep the goal,
   the scope, L1 to L10 and the data model. Remove "the POC", the "13 model calls" POC metric and the kit differences.
   Use the new names.
2. **Build log**: move `STATE.md`, `SEED_README.md` and `CODESPACE_SETUP.md` to `docs/build-process/`. Reword every
   mention of the POC export, `sf_export` and the brand. Keep the honest record of what passed and when.
3. **Delete** these with no replacement: `EXPORT_NOTES.md` and `flows.md` (both gone with `data/sf_export/`). If you
   want to keep the ideas in `flows.md` ("the LLM can pick an article but can't invent one"), they belong in
   `docs/DESIGN_DECISIONS.md` in your own words, with no Flow names.
4. **README**: replace the product names, fix the link to the design decisions (it points to
   `data/sf_export/BUILD_BRIEF.md` today), resolve the two TODO comments, and add `requirements.lock` to the Quick start.
   Add a license once you've chosen one (MIT is common for portfolio code).
5. **Presentation**: re-export `docs/presentation.pdf` with the new product names.
6. **Entire**: if D5 is "don't publish", add a note to `docs/build-process/CODESPACE_SETUP.md`. Don't run
   `git push --all` or push `refs/entire/*` to the public repo. Leave `.entire/settings.json` as it is, or point
   checkpoints at a private remote.
7. **Commit** `requirements.lock` from Phase 1.

**Verify:** `rg -n "sf_export|BUILD_BRIEF" README.md docs` prints nothing except the intended history notes in
`docs/PROVENANCE_REVIEW.md`.

## Phase 5: verify (about 1 hour, mostly waiting on the live tests)

1. **Brand and origin scan.** This must print nothing:
   ```bash
   rg -i -l 'peloton|bike\+|\btread\b(?! one)|sf_export|SF-KB|agent script|Get_Issue_Path|Record_Step_Result|Create_Escalation_Case|Get_Article_Step|Get_Customer_Product_Context|Resolve_Issue|PRX1|X0101|POC org|Peloton_Servicing_Agent' \
     --pcre2 --glob '!docs/PROVENANCE_REVIEW.md' --glob '!plans/**' --glob '!*.pdf'
   ```
   Then check the PDF separately: `pdftotext docs/presentation.pdf - | rg -i 'peloton|bike\+'` prints nothing.
2. **Offline tests:** `python -m pytest -q tests` → all pass. Add `test_no_brand_terms_in_data` to `tests/test_data.py`.
   It should read every file under `data/` and `ontology/` and assert that none contains "peloton" (case-insensitive).
3. **Live tests:** after `rm -rf .cognee_data`, run every live command in the Commands table.
   **Expected:** the same results as the Phase 1 baseline. The gate picks `BikePro-No-Power-Guided` 3/3. Path 1 passes
   3/3 in agentic mode and 1/1 in scripted mode. The return visit starts at step 3, the case findings cover steps 1 to 5,
   and the reason is `Guided troubleshooting step requires support`. LLM calls are about 3 and 4 per visit.
4. **App check:** `streamlit run app.py`, then run Alex's two visits by hand with memory off and then on.
5. **Clean-clone check:** clone the branch into a new folder and follow only the README.
   **Expected:** `check_setup.py` passes, and the demo runs without help.

**STOP** if the gate or Path 1 drops below the baseline. The most likely cause is the new article or intent wording.
Adjust the content first, not the gate prompt. Report it if it still fails.

## Phase 6: publish (only with Ajay's explicit approval for each step)

Every step here changes GitHub and needs a yes first.

1. Create a new **private** repo (D4) and push one squashed commit of the cleaned tree. Don't push `refs/entire/*`, old
   branches or tags. Check: `git ls-remote <new-repo>` shows only `HEAD` and `refs/heads/main`.
2. Review the new repo on GitHub (files, README rendering, no `data/sf_export`). Then make it public.
3. Make the old repo private, or archive and then make it private. Deleting branches doesn't remove `refs/pull/*`
   or old commits from a public repo. If a cached copy matters, ask GitHub Support to purge it.
4. Update any links that point to the old repo: LinkedIn, the résumé (outside this plan, in a separate thread), the
   presentation.

## Phase 7: after the cleanup (separate work)

- Build the memory-on vs off evaluation in `docs/EVALUATION_PLAN.md`. It reuses the Phase 3 test scripts, so it should
  come after this plan.
- The stretch goals: B-17 cross-customer learning (L9) and the L10 experiment.

## Done when

- [ ] Phase 0 decisions are recorded at the top of `docs/DESIGN_DECISIONS.md` (or in `plans/`)
- [ ] `data/sf_export/` no longer exists. `data/spec/` holds the new content
- [ ] The Phase 5 brand scan prints nothing, and `pdftotext` finds no brand terms
- [ ] `python -m pytest -q tests` passes, including `test_no_brand_terms_in_data`
- [ ] Live gate, Path 1 (agentic 3/3, scripted 1/1) and agentic tool tests match the baseline
- [ ] The README works from a clean clone, and its TODO comments are resolved
- [ ] `requirements.lock` is committed
- [ ] (Phase 6, with approval) The new repo has a single clean history and no `refs/entire/*`, and the old repo is private

## Risks and how to handle them

| Risk | Sign | What to do |
| --- | --- | --- |
| New article wording breaks the gate | Gate below 3/3 | Make the `Intent:` lines name the symptom plainly ("Bike Pro won't turn on"), as the old ones did |
| Step replies no longer match the step text | Path 1 records `unclear` or the wrong outcome | Reword the `test_path1.py` replies to match each new step |
| Stale Cognee data | Old article names appear in recall | `rm -rf .cognee_data` and reload |
| Brand left in a binary file | The scan skips PDFs | Use the `pdftotext` check in Phase 5 |
| Old repo still public | Material still reachable | Phase 6, step 3 |
