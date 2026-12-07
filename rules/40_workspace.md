# Workspace Rules

Contract v8.4.3 · loads on projects, scripts, new locations · assumes `AGENTS.core.md`.

## 1. Project scaffold (REQUIRED)
Every `projects/{name}/` needs `.git/` + `origin` remote (N1, `60_multi-agent.md` §7), `.gitignore` (`.env`, `.env.*`, `*.env`, `!.env.example`, `scratch/*`, `!scratch/.gitkeep`, `*.backup`, `*.pem`, `*.key`), `docs/<prefix>_spec.md`/`_handoff.md`/`_tasks.md`, and `scratch/`, `data/`, `src/`, `scripts/` (`.gitkeep`). Use `/create_project` (new) or `/upgrade_project` (existing; `--check-project` `0 FAIL` = standard). (`_artifacts_index.md`, `_scripts_index.md`, `backlog.md` are optional/legacy.)

## 2. Workspace layout (REQUIRED)
Inside `~/.gemini`: code → `projects/[name]/`; global utilities → `scripts/`; exports/reference → `documents/`; `knowledge/` is **retrieval only**. Never write project files to the workspace root.
- **System folders (never create, edit, move, or delete unless user names a file):** `antigravity/`, `antigravity-ide/`, `antigravity-backup/`, `antigravity-browser-profile/`, `config/`, `.agent/`, `.agents/`, `.claude/`, `.codex/`.
- **Tool state vs. user work:** Session docs in `antigravity/brain/<session>/` may be read/edited when directed; logs, config, memory, servers, and `.system_generated/` are off limits. Unsure? Stop and ask. (`40_workspace.md` §2 sets boundary; `10_execution.md` §5 sets confirmation.)

## 3. Parked ideas & backlog (REQUIRED)
Log out-of-scope bugs, debt, or ideas under **Parked Ideas** in `docs/{project}_tasks.md` (or legacy `backlog.md` if present) using `date +%F`: `- [YYYY-MM-DD] <description>` (never fix in the same run, N8).

## 4. Script reuse (REQUIRED)
Before writing a script: (1) check `scripts/` for an existing helper; (2) extend an existing script with a flag/param; (3) write a new one only if none fit, and add a short header comment (does, expects, writes). Never modify source docs with a script (N3).

## 5. Validation (REQUIRED)
- `python ~/.gemini/scripts/validate_pass.py` — diff check (`--check-project`, `--inventory`, `--check-upgrade <ref>`, `--init`, `--print-template`); paste verbatim.
- `python scripts/build_agents.py --check` — verifies `AGENTS.built.md` matches sources.
- `python scripts/deploy_LLM_contract.py --check` — verifies installed copies match repo.
