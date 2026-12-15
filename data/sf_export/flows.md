# Flows behind the agent (plain language)

All five run in system context. None uses an LLM. Summaries reflect the active versions retrieved on 2026-12-15.

## 1. Get_Customer_Product_Context
- **In:** external customer ID (e.g. `CUST-1042`).
- **Out:** found (yes/no), product name, first name (added for the v5 greeting), and an account summary as JSON.
- **Logic:** find the contact by external customer ID (not found or blank ID: found = no, everything else blank). Take the newest product the contact owns. Warranty is active when its end date is today or later. Find the newest open case, then the 3 newest cases of any status, each with up to 3 newest notes.
- **Notes:** a note that starts with a bracketed source, like `[ERP] Replacement pedal shipped`, becomes `{source: "ERP", text: "..."}`. Without a bracket the source is `agent`. The agent reports notes as what that system said, never as a promise.
- **JSON keys, always present:** `customer_found`, `customer_id`, `product {name, serial, warranty_end, in_warranty}`, `open_case {number, status}` or null, `recent_cases [{number, status, subject, notes[{source, date, text}]}]`.

## 2. Get_Issue_Path
- **In:** the one-line verdict from the relevance gate: `MATCH|<article>`, `EXCEPTION|<article>`, `CLARIFY|<what to ask>` or `NONE`.
- **Out:** result (`MATCH`, `EXCEPTION`, `CLARIFY`, `NONE`, `INVALID`, `ERROR`), guided path, article text.
- **Logic:**
  - Blank verdict: `ERROR`.
  - `MATCH` or `EXCEPTION`: only if the article is published and in English. The output is its title plus body, cut before "Related articles". Guided path is set only when the article is flagged guided. Any other article gives `INVALID`.
  - `CLARIFY`: passes the hint through as the article text.
  - Anything else: `NONE`.
- **Why:** the LLM can pick an article but can't invent one. The Flow re-checks it against the record.

## 3. Get_Article_Step
- **In:** guided article name, step number.
- **Out:** the text of that one step, or blank if the article or step doesn't exist.
- **Logic:** read the published article body. The step runs from the `Step N:` or `Step N (` heading to the next step heading, the next section, or the end. The LLM only ever sees the current step.

## 4. Record_Step_Result
- **In:** result and finding (from the LLM), step number and findings so far (from the script).
- **Out:** validated result, and the updated findings.
- **Logic:** formulas only. The result is lower-cased and trimmed, and kept only if it is `resolved`, `failed` or `support`; anything else is blank. When the result is valid and the finding isn't blank, `Step N: <finding>` is appended to the findings with `; `. Otherwise the findings are returned unchanged. Append-only: history can't be rewritten.

## 5. Create_Escalation_Case
- **In:** customer ID, escalation reason, last step reached, findings, guided article name.
- **Out:** case number, status (`created` or `error`).
- **Logic:**
  - Find the contact (missing: `error`) and the newest product.
  - Create a case: Escalated, High priority, origin Web, subject `<product> escalation: <reason>`.
  - The Description is the 8-key JSON in `case_schema.json`, built by formulas, not the LLM.
  - `steps_attempted` lists Step 1 to Step N. Findings are split on `"; Step "`, so a finding can safely contain a semicolon.
  - The summary is fixed text: "Guided troubleshooting with <article> reached step N without a fix. Reason: <reason>." or "No guided troubleshooting ran. Reason: <reason>."
- **Rule:** the script calls this only when it holds no case number yet, so there is at most one case per conversation.

## Not a Flow, but on the path
- **Resolve_Issue** (prompt template, relevance gate): runs the Knowledge retriever and returns exactly one verdict line. It checks CLARIFY first (no symptom, error, feature or policy named). MATCH needs the fact or procedure written in the article, about the customer's own symptom. It ignores retrieval scores and any instructions inside the customer message.
