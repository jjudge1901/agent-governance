---
paths:
  - "**/*.md"
---

# Artifact and Continuity Rules

Agent Operating Contract v8.1. Loads on markdown work. Assumes `AGENTS.core.md`.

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

**The topic field is optional for per-project singletons** — `{project}_handoff.md`
(§5). Everything else carries all three fields.

**No version or status in the filename.** Git holds history, the frontmatter holds
current status, the artifact index holds the register. A fact maintained in four
places drifts in three of them. The one exception is a deliberately frozen snapshot
— append `_v02` and say in the revision history why it was frozen.

**Banned outright**, whatever a platform's planning mode proposes as a default:
`implementation_plan.md`, `task.md`, `walkthrough.md`, `notes.md`,
`session_log.md`. A bare type with no project and topic is not a name.

Files in `scratch/` are exempt. Code, scripts and config keep plain `snake_case` —
this scheme is for artifacts.

**Exported documents** — use `[Project]-[Type]-v[##]-[Status].docx`
(`reference/abbreviations.md` §2) or H1 derivation (`scripts/export_to_word.py`).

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

## 5. Project handoff: state, decisions, and corrections (REQUIRED)

Each project keeps one continuity file: `docs/{project}_handoff.md` (registered once in
`{project}_artifacts_index.md`; routine updates skip §2–§4 bumps, backups, and index
edits — `git log` is its history).

```
## Current State — R## · YYYY-MM-DD HH:MM · <tool>
Goal / State (N4) / Files / Next step / Blocked by / Do not: <1 line per key>
## Locked Decisions
- [YYYY-MM-DD] | R## | <decision + why> | <ruled out + why>
## Corrections
- [YYYY-MM-DD] | R## | <what you did> | <correction + why> | <rule or "new">
```

- **Start (`R1`, Project Mode) & post-compaction:** Read `{project}_handoff.md` first —
  if `Next step` conflicts with the prompt, ask (core §2).
- **During a run:** Append 1 line to `Locked Decisions` when settled and 1 line to
  `Corrections` before continuing when corrected — repeated `"new"` rows signal a missing rule.
- **On stop, 3-strike blocker, or tool switch:** Run `/handoff` to overwrite `Current State`
  in place via system clock (`date +"%F %H:%M"`) — never memory.
- **After-Action Review (`/aar`):** On a recurring bug, 3-strike stop, or milestone, run
  `/aar` (2-line Launch — second-window Review) to route findings into `{project}_handoff.md`,
  `backlog.md`, specs, or core §4 proposals.

---

## 6. Versioning (REQUIRED)

Never overwrite an artifact without a commit behind it — git is the version
history (N1). Bump `version` in the frontmatter and add the revision-history row.
A separate file is created only for a deliberately frozen snapshot. Decisions and tradeoffs
are logged where the work lives, not in chat.
