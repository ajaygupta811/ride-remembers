# Phase 0 decisions

Recorded 2026-12-21 for [CHANGE_PLAN.md](CHANGE_PLAN.md).

| # | Decision |
|---|----------|
| D1 | Ajay owns the content that came from the POC export. KB articles, guided steps, rules, cases and member profiles are **renamed in place** (brand and product names swapped), not rewritten. This replaces the plan's "rewrite from scratch" rule for `data/sf_export/` content. |
| D2 | Ajay wrote the hackathon kit (KB-104 power adapter article, shared cases 00001021/24/30, ontology). It is **rewritten from scratch**: new wording, same format and meaning, so the tests still pass. |
| D3 | Default: fictional brand "Ridewell" (check that it isn't a real fitness brand before use). |
| D4 | Changed 2026-12-21: no new repo. The changes go to the existing `ajaygupta811/ride-remembers` repo. Earlier commits there still hold the removed material. |
| D5 | Default: keep Entire locally and don't push `refs/entire/*` to the public repo. Note: 14 checkpoint refs are already on the current GitHub repo. |
| D6 | The README may mention Agentforce as another platform this design could be built on ("a version of this can also be built on Agentforce"). No customer name and no POC design details. |
| Rules origin | The rules in `engine_rules.json` came from Agent Script, in a **different** POC from the retail one. Describe it that way everywhere, or (per the plan) drop the source line. |
