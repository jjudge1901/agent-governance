---
project: brain
topic:   comments
type:    notes
status:  active
version: "01"
---

# Integration Brain — Sync Notes

## Scope

The sync runs nightly and covers tasks, projects and custom fields. Attachments
are out of scope for the first release.

<!-- @me: the Overview below says attachments are included — which is right? -->

## Overview

The nightly sync covers tasks, projects, custom fields and attachments.

<!-- @me: this paragraph repeats the Scope section almost word for word — cut it or merge it -->

## Schedule

The job runs at 02:00 UTC. Retries are attempted twice, ten minutes apart.

<!-- @me: say what happens after the second retry fails -->

## Fields

| Field | Source | Notes |
|---|---|---|
| `gid` | Asana | primary key |
| `name` | Asana | |
| `due_on` | Asana | date only, no time |

<!-- @me: the Notes column is empty for `name` — put something there or drop the column -->

## Status

Not yet run against the live workspace.
