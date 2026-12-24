---
project: brain
topic:   roles
type:    notes
status:  active
version: "01"
---

# Integration Brain — Roles and Sync

## Roles
The Asana workspace has four roles — admin, member, guest, owner.
Asana admins manage billing. Asana guests cannot see private projects.
Asana owners can delete a project; Asana members cannot.
Do the Asana roles map cleanly onto our internal tiers?

<!-- @me: check whether guest can see task comments — I think they can -->

## Build checklist
- [ ] Wire the Asana OAuth flow
- [ ] Map Asana custom fields
- [ ] Backfill historical Asana tasks
- [x] Draft the schema

## Open items
[DECISION NEEDED] Which Asana workspace is canonical — Operations or Digital?
[DECISION NEEDED] Do we sync Asana comments, or drop them on import?
[TODO] Confirm rate limits — the published docs are ambiguous.

## Status
Role mapping is unverified. No test has been run against the live workspace.
