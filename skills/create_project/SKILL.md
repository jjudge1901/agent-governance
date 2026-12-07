---
name: create_project
description: Scaffolds a brand-new empty project at ~/.gemini/projects/<project>/ using ~/.gemini/scripts/validate_pass.py --init (git init, 5 folders, and continuity trio). Use only when starting a brand-new project (0 -> 1). Not for upgrading existing folders (use /upgrade_project) or design (use /eng_review).
argument-hint: "<project> [goal]"
---

You are executing **New Project Scaffold Creation (`/create_project`)** under `AGENTS.core.md` (`N1`, `N3`, `N4`, `N11`), `rules/30_artifacts.md`, `rules/40_workspace.md`, and `rules/60_multi-agent.md`.

**Scope (`0–1` New Projects Only) —** This skill scaffolds **brand-new or empty folders** only. If `~/.gemini/projects/<project>/` already exists and contains files or `.git/`, **STOP** immediately and tell the user to run `/upgrade_project <path>` instead — never run a passive blank-template retrofit on an existing project.

---

## Pass 1 — Validate Name & Guard Existing Folders 📂

1. **Validate `<project>` folder name and normalized `<prefix>` (`30_artifacts.md` §1) —**
   - Prefer a clean lowercase folder name (`^[a-z0-9-]+$`, e.g., `switchboard`, `camera-enclosure`) — artifact filenames automatically use the normalized lowercase alphanumeric `<prefix>` (`^[a-z0-9]+$`).
2. **Verify target is new or empty —**
   - Check `~/.gemini/projects/<project>/` — if it already exists and has any files or `.git/`, stop and route to `/upgrade_project ~/.gemini/projects/<project>/`.

---

## Pass 2 — Initialize via Single-Source Validator (`--init`) 🏗️

Run the globally deployed validator as the **single template source of truth** (never duplicate starter Markdown blocks inline; inspect templates anytime via `--print-template all`):

```bash
python ~/.gemini/scripts/validate_pass.py --init ~/.gemini/projects/<project> --goal "<user-supplied goal>"
```

This creates `.gitignore` (with `.env`, `.env.*`, `*.env`, `!.env.example`, `scratch/*`, `!scratch/.gitkeep`, `*.backup`, `*.pem`, `*.key`), runs `git init -b main` (`N1`), creates all 5 standard folders (`docs/`, `scripts/`, `scratch/`, `data/`, `src/` with `.gitkeep`), and writes the canonical continuity trio (`docs/<prefix>_spec.md`, `docs/<prefix>_handoff.md`, `docs/<prefix>_tasks.md`).

---

## Pass 3 — Populate `docs/<prefix>_spec.md` 📝

1. Replace the `<describe...>` template placeholders in `docs/<prefix>_spec.md` with real, concise initial content from the user's goal/context (Purpose & Users, Components & Data Flow, Interfaces & Hard Constraints, Non-Goals, `## Sources`, and `## Changelog`).
2. If an `/eng_review` spec was just approved in chat, write that approved specification directly into `docs/<prefix>_spec.md` and populate `T1–Tn` in `docs/<prefix>_tasks.md`.

---

## Pass 4 — Commit, Verify Parity, & Offer Remote (`N4`, `N11`) ✅

1. **Stage and commit locally (`N1`) —**
   - Run `git add -A` and `git commit -m "chore: initialize <project> project scaffold"` inside `~/.gemini/projects/<project>/`.
2. **Verify full Contract v8.4.3 parity (`N4`) —**
   - Run `python ~/.gemini/scripts/validate_pass.py --check-project ~/.gemini/projects/<project> --allow-no-remote` and `git log -n 1 --stat`, and paste both outputs verbatim (`0 FAIL`).
3. **Output Ready-to-Paste Project Startup Prompt:**
   ```text
   Work on the project at ~/.gemini/projects/<project>/.
   Check git status --short -b and read docs/<prefix>_handoff.md + docs/<prefix>_tasks.md in parallel, then execute Next step.
   ```
4. **Ask About Remote Creation (`60_multi-agent.md` §7, `N11`):**
   - Never run `gh repo create` unannounced — end with a `### [DECISION NEEDED]` prompt (*"Create private GitHub remote `origin` and push?"*) offering:
     `gh repo create <project> --private --source=. --remote=origin --push`

---

## Output Rules

1. **New projects (`0 -> 1`) only.** Route any non-empty existing folder to `/upgrade_project`.
2. **Single template source of truth.** Always generate starters via `python ~/.gemini/scripts/validate_pass.py --init`; never hardcode starter templates.
3. **End with the 1-line `R##` footer (`AGENTS.core.md` §3b) —** include `Changed` and `Verified` inline bullets above it.
