---
paths:
  - "**/*.md"
  - "**/docs/mockups/*"
---

# Continuity & Artifact Rules (v9.0)

## 1. Two-File Continuity (REQUIRED)
Every project maintains two living files in `docs/` (validated by `validate_pass.py --check-project`):
- **`docs/<prefix>_spec.md`:** Short, human-approved Source of Truth (`Purpose`, `Architecture`, `Constraints`, `Non-Goals`, `## Sources`, `## Changelog`, plus optional `synced_sha:`). Updated only when approved during a 5-commit drift check or Milestone review.
- **`docs/<prefix>_tasks.md` (Unified Project Board):** Ordered top-down: `## Status` (4 lines: `Now` / `Next` / `Blocked` / `Do not`), `## Standing Decisions` (permanent project constraints only), `## Don't Repeat` (live behavioral watchlist; tag cross-project patterns `[GLOBAL?]` and remove once fixed), `## Milestones` (`### M# · <name>`, 3–7 tickets each), `## Parked Ideas`, and `## Completed`.

## 2. Capture, Milestones, & Automatic Wrap-Up (REQUIRED)
- **Inline cues:** Typing `decision: ...` saves 1 line under `## Standing Decisions`; `correction: ...` saves 1 line under `## Don't Repeat`. Outside those cues, never log routine A/B/C outcomes — only ask *"Save as a standing guardrail?"* for permanent constraints.
- **Milestone triage:** When adding a new feature mid-stream, ask *"current Milestone, new Milestone, or Parked?"* Adding or completing a Milestone triggers a full `_spec.md` + `Don't Repeat` review.
- **Automatic wrap-up (`commit`, `done`, `update tickets`, `wrap up`):** Sweep the chat for missed tickets, `decision:`/`correction:` cues, or unpromoted `scratch/`/mockup keepers → update `docs/<prefix>_tasks.md` → (unless mid-chat `update tickets`) run `validate_pass.py` and commit cleanly.

## 3. Docs Naming (REQUIRED)
Use `docs/<prefix>[_<topic>]_<type>.md` with YAML frontmatter (`project`, `topic`, `type`, `status`, `version`, `created`, `updated`, `tool`, `r_id`, plus `spec:` on `*_tasks.md`; `types: plan, tasks, log, notes, index, review, spec, tests`), `docs/mockups/<prefix>_<topic>_mockup.<html|svg|png>`, `docs/assets/`, and `docs/archive/` (`git mv`, `status: superseded`). No `README.md`, `task.md`, `notes.md`, or `implementation_plan.md` in `docs/` *(session folders/`scratch/` exempt)*.
