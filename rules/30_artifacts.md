---
paths:
  - "**/*.md"
  - "**/docs/mockups/*"
---

# Artifact and Continuity Rules

Agent Operating Contract v8.1. Loads on markdown and mockup work. Assumes `AGENTS.core.md`.

---

## 1. Naming (REQUIRED)

```
project_topic_type.md
```

**Underscore separates fields; hyphen joins words inside a field:**

```
switchboard_sqlite-migration_plan.md
brain_asana-role-sync_tasks.md
brain_encoding-repair_log.md
cma_oak4-enclosure_handoff.md
governance_adherence_tests.md
```

- **project** — one stable lowercase token
- **topic** — specific, hyphen-joined (optional only on `{project}_handoff.md`, §5)
- **type** — one of eleven `.md` types:
  `plan` `tasks` `log` `notes` `handoff` `index` `corrections` `review` `spec`
  `decisions` `tests`

Checkable:
`^[a-z0-9]+(_[a-z0-9-]+)?_(plan|tasks|log|notes|handoff|index|corrections|review|spec|decisions|tests)\.md$`

**Visual mockups** — companion visual mockups live at
`docs/mockups/{project}_{topic}_mockup.<html|svg|png>` (prefer single-file
`.html`/`.svg`; checkable: `^docs/mockups/[a-z0-9]+_[a-z0-9-]+_mockup\.(html|svg|png)$`).
Non-`.md` mockups are exempt from §2–§3 YAML frontmatter and Revision history
tables — `git log` and §4 hold their history and status.

**No version or status in the filename.** Git holds history, frontmatter holds
status, the index holds the register (a fact in four places drifts in three).
Exception: frozen snapshot — append `_v02` and log why in revision history.

**Banned outright** (platform defaults with no project/topic):
`implementation_plan.md`, `task.md`, `walkthrough.md`, `notes.md`, `session_log.md`.

Files in `scratch/` are exempt. Code, scripts and config keep plain `snake_case` —
this scheme is for artifacts.

**Exported documents** — use `[Project]-[Type]-v[##]-[Status].docx`
(`reference/abbreviations.md` §2) or H1 derivation (`scripts/export_to_word.py`).

---

## 2. Artifact header (REQUIRED)

Every `.md` artifact opens with this block so another tool can pick it up without
re-reading the whole file:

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

The first three fields reconstruct the filename. Status lives here — never in the filename.

## 3. Revision history (REQUIRED)

Every `.md` artifact ends with its own changelog. Append, never rewrite:

| Version | Date | Tool | R## | Change |
|---|---|---|---|---|
| 01 | 2026-09-01 | antigravity | R4 | Created — SQLite migration plan |

A version bump without a row is an incomplete edit.

---

## 4. Artifact Index (REQUIRED)

Each project keeps `docs/{project}_artifacts_index.md`:

| Artifact | Type | Status | Version | R## | Summary |
|---|---|---|---|---|---|

Update on creation and every change, including 1 row per companion visual mockup in
`docs/mockups/` (`Type` = `mockup`). **Never delete a row** — mark it `superseded`.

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
history (N1). Bump `version` in frontmatter and add the revision-history row (only
frozen snapshots create a separate file). Log decisions and tradeoffs in the repo, not chat.
