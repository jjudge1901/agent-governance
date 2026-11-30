---
paths:
  - "**/*.md"
  - "**/docs/mockups/*"
---

# Artifact and Continuity Rules

Contract v8.2 · loads on markdown & mockups · assumes `AGENTS.core.md`.

## 1. Naming (REQUIRED)
- Format: `project_topic_type.md` (underscore separates fields; hyphen inside fields; e.g., `switchboard_sqlite-migration_plan.md`). `topic` optional only on `{project}_handoff.md`.
- Types (11): `plan`, `tasks`, `log`, `notes`, `handoff`, `index`, `corrections`, `review`, `spec`, `decisions`, `tests`.
- Regex: `^[a-z0-9]+(_[a-z0-9-]+)?_(plan|tasks|log|notes|handoff|index|corrections|review|spec|decisions|tests)\.md$`
- **Visual mockups:** `docs/mockups/{project}_{topic}_mockup.<html|svg|png>` (prefer `.html`/`.svg`; regex `^docs/mockups/[a-z0-9]+_[a-z0-9-]+_mockup\.(html|svg|png)$`); skip §2–§3 (`git log` + §4 track them).
- **No version/status in filename** (frozen snapshot exception: `_v02`, logged). **Banned:** `implementation_plan.md`, `task.md`, `walkthrough.md`, `notes.md`, `session_log.md`. `scratch/` exempt; code/scripts use `snake_case`. Exports: `[Project]-[Type]-v[##]-[Status].docx`.

## 2–3. Header & Revision history (REQUIRED)
Every `.md` artifact opens with YAML frontmatter (`project`, `topic`, `type`, `status: draft|active|superseded`, `version: "01"`, `created`, `updated`, `tool: antigravity|claude-code|codex`, `r_id: R#`) and ends with an append-only table (`| Version | Date | Tool | R## | Change |`). Version bump without a row is incomplete.

## 4. Artifact Index (REQUIRED)
Keep `docs/{project}_artifacts_index.md` (`| Artifact | Type | Status | Version | R## | Summary |`), 1 row per `docs/mockups/` file (`Type`=`mockup`). Read on demand when creating/renaming/promoting/editing an artifact (not cold startup). Update only on **create, rename, or status change** (skip routine revision bumps). Never delete rows — mark `superseded`.

## 5. Project Handoff & Zero-Loss Handoff Rule (REQUIRED)
One file per project: `docs/{project}_handoff.md` (registered once; routine updates skip §2–§4 bumps, backups, and index edits):
```
## Current State — R## · YYYY-MM-DD HH:MM · <tool>
Goal / State (N4) / Files / Next step / Blocked by / Do not: <1 line each>
## Locked Decisions
- [YYYY-MM-DD] | R## | <decision + why> | <ruled out + why>
## Corrections
- [YYYY-MM-DD] | R## | <what you did> | <correction + why> | <rule or "new">
```
- **Start (`R1`) & post-compaction:** Read `_handoff.md` first; if `Next step` conflicts with prompt, ask (§2).
- **Zero-Loss Handoff Rule:** No char/line cap and no auto-archiving on `Locked Decisions` or `Corrections` — keep full `"what + why | ruled out + why"` and exact user quotes/examples. Link `file:line` instead of pasting long commands/code. Log permanent decisions/constraints only (skip staging chores in `git log`); archive superseded milestones only with `[DECISION NEEDED]` approval if nearing `read_file`'s `46 KB` / `800`-line limit.
- **During a run:** Append 1 line to `Locked Decisions` when settled and `Corrections` before continuing when corrected (repeated `"new"` signals a missing rule).
- **Stop / 3-strike / tool switch:** Run `/handoff` (system clock `date +"%F %H:%M"`). Recurring bug / 3-strike / milestone: run `/aar`.

## 6. Versioning (REQUIRED)
Never overwrite an artifact without a commit behind it (N1). Bump frontmatter `version` + append revision row. Log decisions in repo, not chat.
