# Workspace Rules

Contract v8.2 · loads on projects, scripts, new locations · assumes `AGENTS.core.md`.

## 1. Project scaffold (REQUIRED)
Every `projects/{name}/` needs `.git/` (N1), `.gitignore` (ignoring `scratch/*` except `.gitkeep`, `.env`, `*.backup`), `backlog.md`, `docs/{name}_artifacts_index.md`, `docs/{name}_handoff.md`, `scripts/{name}_scripts_index.md`, and `scratch/`, `data/`, `src/` (`.gitkeep`). Run `/create_project <name>` to scaffold or retrofit.

## 2. Workspace layout (REQUIRED)
Inside `~/.gemini`: code → `projects/[name]/`; global utilities → `scripts/`; exports/reference → `documents/`; `knowledge/` is **retrieval only**. Never write project files to the workspace root.
- **System folders (never create, edit, move, or delete unless user names a file):** `antigravity/`, `antigravity-ide/`, `antigravity-backup/`, `antigravity-browser-profile/`, `config/`, `.agent/`, `.agents/`, `.claude/`, `.codex/`.
- **Tool state vs. user work:** Session docs in `antigravity/brain/<session>/` may be read/edited when directed; logs, config, memory, servers, and `.system_generated/` are off limits. Unsure? Stop and ask. (`40_workspace.md` §2 sets boundary; `10_execution.md` §5 sets confirmation.)

## 3. Backlog protocol (REQUIRED)
Log out-of-scope bugs/debt/ideas to `backlog.md` using `date +%F`: `- [YYYY-MM-DD] | Bug|Feature|TechDebt | description` (never fix in the same run, N8).

## 4. Script reuse (REQUIRED)
Before writing a script: (1) read `scripts/{project}_scripts_index.md`; (2) extend an existing script with a flag/param (`Revise`); (3) write a new one only if none fit, and state which you checked and why. Add a header comment (does, expects, writes, R##). Update `_scripts_index.md` on create, rename, or status change. Never modify source docs with a script (N2).

## 5. Validation (REQUIRED)
- `python scripts/validate_pass.py` — post-pass check (encoding, prose, flags, `@me:`, `[x]` flips, mockups); paste verbatim.
- `python scripts/build_agents.py --check` — verifies `AGENTS.built.md` matches sources.
- `python scripts/deploy_LLM_contract.py --check` — verifies installed copies match repo.
