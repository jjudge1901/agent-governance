---
name: create_project
description: Scaffolds a new project (or retrofits an existing folder) under C:\Users\<user>\.gemini\projects\<project>\ with git init (N1), all 5 standard subfolders (docs/, scripts/, scratch/, data/, src/), and all required Markdown and config files (.gitignore, backlog.md, docs/<project>_artifacts_index.md, docs/<project>_handoff.md, scripts/<project>_scripts_index.md). Use when starting a new project, after approving a /kickoff_eng_review design, or when opening an existing project folder that is missing its git repo or required continuity files.
---

You are executing **Project Scaffold Creation (`/create_project`)** under `AGENTS.core.md` (`N1`, `N3`, `N4`, `N11`), `rules/30_artifacts.md`, `rules/40_workspace.md`, and `rules/60_multi-agent.md`.

| Input | Mode | Behavior |
|---|---|---|
| `/create_project <project> [goal]` *(folder does not exist)* | **New Project Mode** | Creates `C:\Users\<user>\.gemini\projects\<project>\`, runs `git init -b main` first (`N1`), builds all 5 subfolders (`docs/`, `scripts/`, `scratch/`, `data/`, `src/`) and all required `.md` / `.gitignore` / `.gitkeep` files, makes the initial commit, and outputs the project startup prompt. |
| `/create_project <project>` *(folder already exists)* | **Retrofit Mode** | Non-destructively adds any missing scaffold pieces (`.git/`, `.gitignore`, the 5 subfolders, `backlog.md`, `docs/<project>_artifacts_index.md`, `docs/<project>_handoff.md`, `scripts/<project>_scripts_index.md`) without overwriting any existing file (`N3`). |

---

## Pass 1 — Validate Name, Clock, & Initialize Git (`N1`) 📂

1. **Validate `<project>` token (`30_artifacts.md` §1):**
   - `<project>` must be a single lowercase token (`^[a-z0-9-]+$`, e.g., `switchboard`, `cma`, `camera-enclosure`). For artifact filenames (`<prefix>_<topic>_<type>.md`), `<prefix>` strips hyphens (`^[a-z0-9]+$`) so filenames pass `30_artifacts.md` §1's regex (`^[a-z0-9]+(_[a-z0-9-]+)?_(plan|tasks|log|notes|handoff|index|corrections|review|spec|decisions|tests)\.md$`).
2. **Fetch real system clock (`30_artifacts.md` §6):**
   - Run `Get-Date -Format "yyyy-MM-dd HH:mm"` (or `date +"%F %H:%M"`). Never guess dates from memory.
3. **Initialize Git before any file write (`N1`):**
   - Create `C:\Users\<user>\.gemini\projects\<project>\` if it does not exist.
   - If `.git/` does not exist inside `C:\Users\<user>\.gemini\projects\<project>\`, run `git init -b main` before creating any file.
   - If `.git/` already exists, run `git status --short` first (`N1`). If dirty, stop and report before writing.

---

## Pass 2 — Create All 5 Standard Subfolders & `.gitkeep` Files 📁

Create all five standard subdirectories under `C:\Users\<user>\.gemini\projects\<project>\` so agents never invent custom folder names (`code/`, `temp/`, `bin/`):

```text
projects/<project>/
├── .git/
├── .gitignore
├── backlog.md
├── docs/
│   ├── <prefix>_artifacts_index.md
│   └── <prefix>_handoff.md
├── scripts/
│   └── <prefix>_scripts_index.md
├── scratch/
│   └── .gitkeep
├── data/
│   └── .gitkeep
└── src/
    └── .gitkeep
```

- Create zero-byte `.gitkeep` files inside `scratch/`, `data/`, and `src/` (if those folders are otherwise empty) so Git tracks and pushes the complete directory structure to a second machine (`60_multi-agent.md` §8).

---

## Pass 3 — Populate Required Markdown & Config Files 📝

In **Retrofit Mode**, skip any file that already exists on disk (`N3`). Otherwise, write UTF-8 files using these exact schemas:

### 1. `.gitignore`
Ignores throwaway `scratch/` backups (`20_documents.md` §2) and secrets (`10_execution.md` §5) while keeping `scratch/.gitkeep` tracked:
```gitignore
# Scratch backups & prototypes (keep folder via .gitkeep)
scratch/*
!scratch/.gitkeep
*.backup
*.bak

# Secrets & credentials (10_execution.md §5)
.env
.env.*
*.pem
*.key

# Runtime & OS
__pycache__/
*.pyc
node_modules/
.DS_Store
Thumbs.db
```

### 2. `backlog.md` (`40_workspace.md` §3)
```markdown
# Backlog — <project>

Out-of-scope findings, tech debt, and bugs found during execution (`rules/40_workspace.md` §3). Never fixed in the same run they are found (`N8`).

```
- [YYYY-MM-DD] | Bug|Feature|TechDebt | description
```

---
```

### 3. `docs/<prefix>_artifacts_index.md` (`30_artifacts.md` §2–§4)
```markdown
---
project: <prefix>
topic:   artifacts
type:    index
status:  active
version: "01"
created: YYYY-MM-DD
updated: YYYY-MM-DD
tool:    <antigravity|claude-code|codex>
r_id:    R1
---

# Artifact Index — <project>

The register of what exists in this project (`rules/30_artifacts.md` §4). Update on creation and on every change; **never delete a row** — mark it `superseded`.

---

## Artifacts

| Artifact | Type | Status | Version | R## | Summary |
|---|---|---|---|---|---|
| `docs/<prefix>_artifacts_index.md` | index | active | 01 | R1 | This file — register of project artifacts |
| `docs/<prefix>_handoff.md` | handoff | active | 01 | R1 | Single project continuity file (`Current State`, `Locked Decisions`, `Corrections`) |
| `scripts/<prefix>_scripts_index.md` | index | active | 01 | R1 | Script inventory (`40_workspace.md` §4) |

---

## Revision history

| Version | Date | Tool | R## | Change |
|---|---|---|---|---|
| 01 | YYYY-MM-DD | <tool> | R1 | Created — initial project scaffold via `/create_project` |
```
*(In Retrofit Mode, also add rows for any pre-existing `docs/*.md` files found in the folder.)*

### 4. `docs/<prefix>_handoff.md` (`30_artifacts.md` §5–§6 & `/handoff`)
```markdown
---
project: <prefix>
type:    handoff
status:  active
version: "01"
created: YYYY-MM-DD
updated: YYYY-MM-DD
tool:    <antigravity|claude-code|codex>
r_id:    R1
---

# <project> — Handoff

## Current State — R1 · YYYY-MM-DD HH:MM · <tool>
Goal:       <user-supplied goal, or "Initialize <project> scaffold and define first milestone.">
State:      Project scaffold initialized at `C:\Users\<user>\.gemini\projects\<project>\` with `.git/`, all 5 standard subfolders (`docs/`, `scripts/`, `scratch/`, `data/`, `src/`), and required continuity files (`git status --short` → clean).
Files:      `docs/<prefix>_handoff.md`, `docs/<prefix>_artifacts_index.md`, `scripts/<prefix>_scripts_index.md`, `backlog.md`
Next step:  <first concrete task, or "Define initial specification / plan.">
Blocked by: none
Do not:     none

## Locked Decisions
- [YYYY-MM-DD] | R1 | Initialize `<project>` with the full 5-folder standard scaffold (`docs/`, `scripts/`, `scratch/`, `data/`, `src/`) and unified single-file handoff (`docs/<prefix>_handoff.md`) | Ruled out ad-hoc folder creation or split continuity files to prevent missing git tracking and cross-chat amnesia.

## Corrections
```

### 5. `scripts/<prefix>_scripts_index.md` (`40_workspace.md` §4)
```markdown
---
project: <prefix>
topic:   scripts
type:    index
status:  active
version: "01"
created: YYYY-MM-DD
updated: YYYY-MM-DD
tool:    <antigravity|claude-code|codex>
r_id:    R1
---

# Scripts Index — <project>

The script inventory required by `rules/40_workspace.md` §4. **Read this before writing any script.** If an existing script does the job, or does it with a flag, extend that one instead. No script may modify a source document (`N2`).

| Script | Does | Writes | Created |
|---|---|---|---|

---

## Revision history

| Version | Date | Tool | R## | Change |
|---|---|---|---|---|
| 01 | YYYY-MM-DD | <tool> | R1 | Created — initial script inventory via `/create_project` |
```

---

## Pass 4 — Commit, Verify, & Output Startup Prompt ✅

1. **Stage, Commit, and Verify (`N1`, `N4`):**
   - Run `git add .` and `git commit -m "chore: initialize <project> project scaffold"`.
   - Run `git status --short` and `git log -n 1 --stat` and paste the output verbatim (`N4`).
2. **Output Ready-to-Paste Project Startup Prompt:**
   ```text
   Work on the project at C:\Users\<user>\.gemini\projects\<project>\.
   Read docs/<prefix>_handoff.md (Current State, Locked Decisions, and Corrections) and docs/<prefix>_artifacts_index.md before anything else; if the project scaffold is missing or incomplete, run /create_project <project> first, then execute Next step.
   ```
3. **Ask About Remote Creation (`60_multi-agent.md` §8, `N11`):**
   - Because creating a GitHub repository is an external action outside local git (`N11`), never run `gh repo create` unannounced. End with a `### [DECISION NEEDED]` prompt asking whether to run:
     `gh repo create <project> --private --source=. --remote=origin --push`

---

## Output Rules

1. **Git Before Any Write (`N1`).** Never write a file before `.git/` exists in `C:\Users\<user>\.gemini\projects\<project>\`.
2. **Never Overwrite Existing Files in Retrofit Mode (`N3`).** Only create missing folders and files.
3. **End with the `R##` Completion Evidence Table (`AGENTS.core.md` §3b).**
