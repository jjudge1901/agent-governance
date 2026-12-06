---
name: create_project
description: Scaffolds or retrofits ~/.gemini/projects/<project>/ with git init, 5 folders, and continuity files. Use when starting/retrofitting a project. Not for design (/eng_review).
argument-hint: "<project> [goal]"
---

You are executing **Project Scaffold Creation (`/create_project`)** under `AGENTS.core.md` (`N1`, `N3`, `N4`, `N11`), `rules/30_artifacts.md`, `rules/40_workspace.md`, and `rules/60_multi-agent.md`.

| Input | Mode | Behavior |
|---|---|---|
| `/create_project <project> [goal]` *(folder does not exist)* | **New Project Mode** | Creates `~/.gemini/projects/<project>/`, runs `git init -b main` first (`N1`), builds all 5 subfolders (`docs/`, `scripts/`, `scratch/`, `data/`, `src/`) and required `.gitignore`, `.gitkeep`, `docs/<prefix>_handoff.md`, and `docs/<prefix>_tasks.md` files, makes the initial commit, and outputs the project startup prompt. |
| `/create_project <project>` *(folder already exists)* | **Retrofit Mode** | Non-destructively adds any missing scaffold pieces (`.git/`, `.gitignore`, the 5 subfolders + `.gitkeep`, `docs/<prefix>_handoff.md`, `docs/<prefix>_tasks.md`) without overwriting any existing file (`N3`). Optional legacy files (`backlog.md`, `_artifacts_index.md`, `_scripts_index.md`) are kept if present and skipped if absent (`30_artifacts.md` §4, `40_workspace.md` §1). |

---

## Pass 1 — Validate Name, Clock, & Initialize Git (`N1`) 📂

1. **Validate `<project>` token (`30_artifacts.md` §1):**
   - `<project>` must be a single lowercase token (`^[a-z0-9-]+$`, e.g., `switchboard`, `cma`, `camera-enclosure`). For artifact filenames (`<prefix>_<topic>_<type>.md`), `<prefix>` strips hyphens (`^[a-z0-9]+$`) so filenames pass `30_artifacts.md` §1's regex (`^[a-z0-9]+(_[a-z0-9-]+)?_(plan|tasks|log|notes|handoff|index|corrections|review|spec|decisions|tests)\.md$`).
2. **Fetch real system clock (`30_artifacts.md` §6):**
   - Run `Get-Date -Format "yyyy-MM-dd HH:mm"` (or `date +"%F %H:%M"`). Never guess dates from memory.
3. **Initialize Git before any file write (`N1`):**
   - Create `~/.gemini/projects/<project>/` if it does not exist.
   - If `.git/` does not exist inside `~/.gemini/projects/<project>/`, run `git init -b main` before creating any file.
   - If `.git/` already exists, run `git status --short -b` first (`N1`). If dirty, stop and report before writing.

---

## Pass 2 — Create All 5 Standard Subfolders & `.gitkeep` Files 📁

Create all five standard subdirectories under `~/.gemini/projects/<project>/` so agents never invent custom folder names (`code/`, `temp/`, `bin/`):

```text
projects/<project>/
├── .git/
├── .gitignore
├── docs/
│   ├── <prefix>_handoff.md
│   └── <prefix>_tasks.md
├── scripts/
│   └── .gitkeep
├── scratch/
│   └── .gitkeep
├── data/
│   └── .gitkeep
└── src/
    └── .gitkeep
```

- Create zero-byte `.gitkeep` files inside `scripts/`, `scratch/`, `data/`, and `src/` (if those folders are otherwise empty) so Git tracks and pushes the complete directory structure to a second machine (`60_multi-agent.md` §7).
- `_artifacts_index.md`, `_scripts_index.md`, and separate `backlog.md` are **optional** under v8.4 (`30_artifacts.md` §1–§4, `40_workspace.md` §1) — do not create them on new repos, and preserve them untouched in Retrofit Mode (`N3`).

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

### 2. `docs/<prefix>_handoff.md` (`30_artifacts.md` §5 & `/handoff`)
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
State:      Project scaffold initialized at `~/.gemini/projects/<project>/` with `.git/`, all 5 standard subfolders (`docs/`, `scripts/`, `scratch/`, `data/`, `src/`), and required continuity files (`git status --short -b` → clean).
Files:      `docs/<prefix>_handoff.md`, `docs/<prefix>_tasks.md`
Next step:  <first concrete task, or "Define initial specification / plan and populate docs/<prefix>_tasks.md.">
Blocked by: none
Do not:     none

## Locked Decisions
- [YYYY-MM-DD] | R1 | Initialize `<project>` with the full 5-folder standard scaffold (`docs/`, `scripts/`, `scratch/`, `data/`, `src/`), single-file handoff (`docs/<prefix>_handoff.md`), and Living Ticket Board (`docs/<prefix>_tasks.md`) | Ruled out ad-hoc folder creation, split continuity files, or separate `backlog.md` tracking to prevent missing git tracking and cross-chat amnesia.

## Corrections
```

### 3. `docs/<prefix>_tasks.md` (`30_artifacts.md` §5 Living Ticket Board)
```markdown
---
project: <prefix>
topic:   initial-roadmap
type:    tasks
status:  active
version: "01"
created: YYYY-MM-DD
updated: YYYY-MM-DD
tool:    <antigravity|claude-code|codex>
r_id:    R1
spec:    none
asana:   unlinked
---

# <project> — Living Ticket Board

## Original Spec Tickets (T#)
- *(None yet — populate `T1–Tn` with testable *Done When* checks after `/eng_review` or initial spec approval.)*

## Approved Mid-Build Additions (A#)
- *(None yet — log approved mid-build scope additions here as `- [ ] **A1 [ADDED · YYYY-MM-DD]** ...` without derailing the active commit.)*

## Parked Ideas
- *(None yet — log out-of-scope ideas, tech debt, or deferred bugs here as `- [YYYY-MM-DD] <description>` per `40_workspace.md` §3.)*
```
*(In Retrofit Mode, if an older repo already uses `backlog.md` or `docs/<prefix>_artifacts_index.md`, preserve them untouched (`N3`) and create `docs/<prefix>_tasks.md` alongside them.)*

---

## Pass 4 — Commit, Verify, & Output Startup Prompt ✅

1. **Stage, Commit, and Verify (`N1`, `N4`):**
   - Run `git add .` and `git commit -m "chore: initialize <project> project scaffold"`.
   - Run `git status --short` and `git log -n 1 --stat` and paste the output verbatim (`N4`).
2. **Output Ready-to-Paste Project Startup Prompt:**
   ```text
   Work on the project at ~/.gemini/projects/<project>/.
   If .git/, docs/<prefix>_handoff.md, or docs/<prefix>_tasks.md is missing, run /create_project <project> first; otherwise run git status --short -b and read docs/<prefix>_handoff.md + docs/<prefix>_tasks.md in parallel, then execute Next step.
   ```
3. **Ask About Remote Creation (`60_multi-agent.md` §7, `N11`):**
   - Because creating a GitHub repository is an external action outside local git (`N11`), never run `gh repo create` unannounced — end with a `### [DECISION NEEDED]` prompt asking whether to run:
     `gh repo create <project> --private --source=. --remote=origin --push`

---

## Output Rules

1. **Git Before Any Write (`N1`).** Never write a file before `.git/` exists in `~/.gemini/projects/<project>/`.
2. **Never Overwrite Existing Files in Retrofit Mode (`N3`).** Only create missing folders and files.
3. **End with the 1-line `R##` footer (`AGENTS.core.md` §3b) —** include `Changed` and `Verified` inline bullets above it.
