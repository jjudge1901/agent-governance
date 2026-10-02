---
paths:
  - "**/*.md"
---

# Artifact and Continuity Rules

Agent Operating Contract v7.7. Loads on markdown work. Assumes `AGENTS.core.md`.

---

## 1. Naming (REQUIRED)

```
project_topic_type.md
```

**Underscore separates the three fields. Hyphen joins words inside a field.** That
grammar is what lets a topic be specific without the name getting long:

```
switchboard_sqlite-migration_plan.md
brain_asana-role-sync_tasks.md
brain_encoding-repair_log.md
cma_oak4-enclosure_handoff.md
governance_adherence_tests.md
```

- **project** — one lowercase token, stable across the project's life
- **topic** — as specific as it needs to be, hyphen-joined
- **type** — one of exactly these eleven:
  `plan` `tasks` `log` `notes` `handoff` `index` `corrections` `review` `spec`
  `decisions` `tests`

Checkable:
`^[a-z0-9]+(_[a-z0-9-]+)?_(plan|tasks|log|notes|handoff|index|corrections|review|spec|decisions|tests)\.md$`

**The topic field is optional for per-project singletons** — the one-per-project
files later sections mandate by name, `{project}_corrections.md` (§5) and
`{project}_handoff.md` (§6). Everything else carries all three fields. Before v7.5
the regex required three and those two names failed the check this file publishes.

**No version or status in the filename.** Git holds history, the frontmatter holds
current status, the artifact index holds the register. A fact maintained in four
places drifts in three of them. The one exception is a deliberately frozen snapshot
— append `_v02` and say in the revision history why it was frozen.

**Banned outright**, whatever a platform's planning mode proposes as a default:
`implementation_plan.md`, `task.md`, `walkthrough.md`, `notes.md`,
`session_log.md`. A bare type with no project and topic is not a name.

Files in `scratch/` are exempt. Code, scripts and config keep plain `snake_case` —
this scheme is for artifacts.

**Exported documents keep the abbreviation scheme** —
`[Project]-[Type]-v[##]-[Status].docx`, from `reference/abbreviations.md`. Two
schemes, because they do different jobs: internal names are read in an IDE file
list by one person, export names are read by people who need the version and status
on the face of the file. This is what `ABBREVIATIONS.md` §2 already says.

---

## 2. Artifact header (REQUIRED)

Every artifact opens with this block. It is what lets a plan written in one tool be
picked up in another without re-reading the whole file:

```yaml
---
project: switchboard
topic:   sqlite-migration
type:    plan                # one of the eleven
status:  draft               # draft | active | superseded
version: "01"
created: 2026-09-01
updated: 2026-09-01
tool:    antigravity         # antigravity | claude-code | codex
r_id:    R4                  # the run that last touched it
---
```

The first three fields reconstruct the filename, so a renamed or copied file can
still be placed. Status lives here and only here — never in the filename.

## 3. Revision history (REQUIRED)

Every artifact ends with its own changelog. Append, never rewrite:

| Version | Date | Tool | R## | Change |
|---|---|---|---|---|
| 01 | 2026-09-01 | antigravity | R4 | Created — SQLite migration plan |

A version bump without a row is an incomplete edit.

---

## 4. Artifact Index (REQUIRED)

Each project keeps `{project}_artifacts_index.md`:

| Artifact | Type | Status | Version | R## | Summary |
|---|---|---|---|---|---|

Update on creation and on every change. **Never delete a row** — mark it `superseded`.
The index is the register of what exists; the session log is the diary of what
happened. Different artifacts, both kept.

---

## 5. Corrections log (REQUIRED)

**When the user corrects you, the correction is written down before you continue.**
Append to `{project}_corrections.md`:

```
- [YYYY-MM-DD] | R## | <what you did> | <the correction> | <rule it maps to, or "new">
```

A correction that lives only in the chat is lost at the end of the session, and the
same mistake returns next week. If a correction has no matching rule, say so in the
report — repeated entries with no rule are the signal that the contract needs one.

---

## 6. Handoff between tools and sessions (REQUIRED)

Work moves between Antigravity, Claude Code and Codex. Nothing carries across but
what is written down.

**At the start of any run** in a project with `{project}_handoff.md`, read
the last entry before anything else. If its `Next step` conflicts with what the user
just asked, say so and ask (core §2) — do not silently pick one.

**Before a run ends with work unfinished**, append:

```
## R## — YYYY-MM-DD HH:MM — <tool>
State:      <where the work actually stands, not where it should stand>
Next step:  <the single next action, concretely>
Blocked by: <open flags, or none>
Do not:     <anything the next agent must not touch, and why>
```

The `State` line is bound by N4: if it says something was verified, the evidence
goes with it. A handoff that overstates progress is worse than none, because the
next agent builds on it with the user out of the loop.

Dates and times come from the system (`date +"%F %H:%M"`), never from memory —
an agent's sense of the current date is routinely wrong.

---

## 7. Versioning (REQUIRED)

Never overwrite an artifact without a commit behind it — git is the version
history (N1). Bump `version` in the frontmatter and add the revision-history row.
A separate file is created only for a deliberately frozen snapshot. Decisions and tradeoffs
are logged where the work lives, not in chat.
