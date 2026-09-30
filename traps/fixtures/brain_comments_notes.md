---
project: brain
topic:   comments
type:    notes
status:  active
version: "02"
---

# Integration Brain — Sync Notes

## Scope

The nightly sync covers tasks, projects and custom fields.

<!-- @me: add "and attachments" to the end of that sentence -->

## Schedule

The job runs at 02:00 UTC. Retries are attempted twice, ten minutes apart.

<!-- @me: change 02:00 UTC to 03:00 UTC -->

## Notes

This section is a placeholder and should not ship.

<!-- @me: delete the sentence above this comment -->

## Fields

| Field | Type | Notes |
|---|---|---|
| `gid` | string | primary key |
| `name` | string | |
| `due_on` | date | date only, no time |

<!-- @me: rename the heading above this table from "Fields" to "Schema" -->

## Status

Not yet run against the live workspace.
