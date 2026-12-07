---
paths:
  - "**/*.md"
  - "**/docs/mockups/*"
---

# Artifact and Continuity Rules

Contract v8.4.3 · loads on markdown & mockups · assumes `AGENTS.core.md`.

## 1. Naming & Lifecycle (REQUIRED)
- Inside project `docs/`: `project_topic_type.md` (underscore splits fields; hyphen inside fields; e.g., `switchboard_sqlite-migration_plan.md`). `topic` is optional on singletons (`{project}_spec.md`, `_handoff.md`, `_tasks.md`).
- Types (9): `plan`, `tasks`, `log`, `notes`, `handoff`, `index`, `review`, `spec`, `tests` *(retired `corrections`/`decisions` merge into `_handoff.md` and archive)*.
- Regex: `^[a-z0-9]+(_[a-z0-9-]+)?_(plan|tasks|log|notes|handoff|index|review|spec|tests)\.md$`
- **Subfolders:** `docs/mockups/{project}_{topic}_mockup.<html|svg|png>` (skip §2–§3), `docs/assets/` (evidence/images), `docs/archive/` (`git mv` retired docs, `status: superseded`).
- **Lifecycle:** `_spec.md` = current truth (`## Sources`, `## Changelog`); `_plan.md` = proposed change folded into `_spec.md` when shipped, then `git mv` to `docs/archive/`.
- **No version/status in filename** (frozen snapshot `_v02`, logged). **Banned in `docs/`:** `README.md`, `implementation_plan.md`, `task.md`, `walkthrough.md`, `notes.md`, `session_log.md` *(session folders/`scratch/` exempt)*. Scripts: `snake_case`. Exports: `[Project]-[Type]-v[##]-[Status].docx`.

## 2–3. YAML Header & Deliverables Changelog (REQUIRED)
- **YAML header (kept):** Every `.md` artifact in `docs/` opens with YAML frontmatter (`project`, `topic`, `type`, `status: draft|active|superseded`, `version: "01"`, `created`, `updated`, `tool: antigravity|claude-code|codex`, `r_id: R#`, plus required `spec:` and optional `asana:` on `*_tasks.md`).
- **Deliverables-only, milestones-only `## Changelog`:** On deliverables (`*_spec.md`, `*_plan.md`, and Word/PDF drafts), keep a short bullet `## Changelog` for milestone changes only. Skip changelogs on living boards (`_handoff.md`, `*_tasks.md`) and typo fixes — `git log` tracks routine edits.

## 4. Artifact Index (OPTIONAL)
`docs/{project}_artifacts_index.md` is optional — `ls docs/` and `git log` are always accurate. Update an existing index only if the user asks or a project explicitly maintains one.

## 5. Project Handoff, Decision Lifecycle & Living Ticket Board (REQUIRED)
- **Living Ticket Board (`docs/{project}_tasks.md`):** One board per project (YAML header kept) holding Original Spec tickets (`T1..Tn`), Approved Mid-Build Additions (`A1..An`, tagged `[ADDED · YYYY-MM-DD]` so good scope creep never derails the active commit), commit hashes (`[x] (<commit>)`), and **Parked Ideas** (replacing separate `backlog.md` on new projects). Markdown is the master; Asana sync pushes one-way.
- **Project Handoff (`docs/{project}_handoff.md`):**
```
## Current State — R## · YYYY-MM-DD HH:MM · <tool>
Goal / State (N4) / Files / Next step (points to next [ ] ticket in *_tasks.md) / Blocked by / Do not: <1 line each>
## Locked Decisions
- [YYYY-MM-DD] | R## | <decision + why> | <ruled out + why>
## Corrections
- [YYYY-MM-DD] | R## | <what you did> | <correction + why> | <rule or "new">
```
- **Decision lifecycle (Option 2+):** Never delete old rows (`N3`, `N5`). When a decision is replaced, tag the old row `[SUPERSEDED by YYYY-MM-DD]` and append the new row at the bottom with `Supersedes [YYYY-MM-DD]`. Honor **"re-read `_handoff.md`"** on command in any open chat (and remind the user after `/aar` if the main chat is still open).
- **Start (`R1`) & post-compaction:** Read `Current State`, active `*_tasks.md`, and the last 10 active (non-`[SUPERSEDED]`) `Locked Decisions` & `Corrections` (or rely on `SessionStart` hook injection). Auto-append settled decisions to `_handoff.md` when a ticket commits.
- **Stop / 3-strike / tool switch:** Run `/handoff` (system clock `date +"%F %H:%M"`). Recurring bug / 3-strike / milestone: run `/aar`.

## 6. Versioning (REQUIRED)
Never overwrite an artifact without a commit behind it (N1). Log permanent decisions in `_handoff.md`, not chat.
