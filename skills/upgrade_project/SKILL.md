---
name: upgrade_project
description: Upgrades any existing pre-v8.4 or legacy repository to full Contract v8.4.3 parity using ~/.gemini/scripts/validate_pass.py (--check-project, --inventory, --check-upgrade). Use when the user explicitly types /upgrade_project to audit, consolidate docs, normalize structure, and prove zero-loss parity on an existing project. Not for brand-new empty folders (use /create_project) or bug-fixing (use /fix_code).
argument-hint: "[project-path]"
disable-model-invocation: true
---

You are executing **Project Upgrade (`/upgrade_project`)** under `AGENTS.core.md` (`N1`, `N3`, `N4`, `N5`, `N8`, `N10`, `N11`), `rules/30_artifacts.md`, `rules/40_workspace.md`, and `rules/60_multi-agent.md`.

Your target outcome: after upgrade, the repository has **zero practical difference** from a project created under Contract v8.4.3 — passing `python ~/.gemini/scripts/validate_pass.py --check-project <path>` (`0 FAIL`) AND proving zero content loss via `--check-upgrade <baseline-commit> <path>` (`0 FAIL`). Never drop blank starter templates next to legacy files and never archive a file unread.

---

## Stage 1 — Read-Only Audit, Baseline, & Preflight 🔍

1. **Resolve target path & record baseline:**
   - Default to the active workspace (`~/.gemini/projects/<project>/`) unless `[project-path]` is given.
   - If `.git/` exists, record `baseline_sha = git rev-parse HEAD` and check `git status --short -b` (`N1` — stop via `[DECISION NEEDED]` if dirty). If `.git/` is missing, note `pre-git` (do **not** run `git init` until preflight safety checks pass).
   - **Main-checkout rule & worktree guard:** Run `/upgrade_project` on the main checkout whenever possible. If this chat is in a git worktree and `[project-path]` points to the main checkout, stop via `[DECISION NEEDED]` before touching any file. If the upgrade runs in a worktree, merging back into `main` is part of this skill and must appear in `_handoff.md`'s `Next step`.
2. **Run deterministic read-only audit & inventory:**
   - `python ~/.gemini/scripts/validate_pass.py --check-project <path> --allow-dirty`
   - `python ~/.gemini/scripts/validate_pass.py --inventory <path>`
   - Confirm the normalized lowercase alphanumeric `<prefix>` (e.g., `msoffice365`, `nvx`, `partygame`, `resumebuilder`, or `validate_pass.json` `project_prefix`) and detected repo profile (`code` vs. `doc-ops`).
   - **Context discipline:** Never read the source of `validate_pass.py`; run it and read its output.
   - **Windows sandbox hint:** If `python ~/.gemini/scripts/validate_pass.py` fails with `[Errno 13]`, worktree `git` fails with `not a git repository: (NULL)`, or `git ls-remote` fails with `403` inside the Windows sandbox, re-run that command with `BypassSandbox: true`.
3. **Run baseline smoke test & repo validators (`code` repos):**
   - Before moving any files, run the existing test suite (`--run-smoke` for Python/configured `smoke_test`, or the repo's native test command such as `npm test` / `vitest` when `--run-smoke` warns it cannot auto-run) and any repo-owned validator scripts (e.g., `validate_phase0.py` or similar in `scripts/`), and record both baseline results (`N4`).
4. **Preflight safety check before any `git init` or staging (`10_execution.md` §5):**
   - Review `.gitignore` gaps (`.env`, `.env.*`, `*.env`, `!.env.example`, `scratch/*`, `!scratch/.gitkeep`, `*.backup`, `*.pem`, `*.key`), exposed secrets/credentials, `>25 MB` binaries, and whether `origin` remote exists. If secrets or oversized binaries are exposed, stop and resolve them with the user before initializing or staging.

---

## Stage 2 — Full Document Read & Batched Approval Plan 📋

1. **Read every legacy source document in full (`N10`):**
   - Read every doc in `docs/` (including `docs/archive/` and every doc about to be archived), root `backlog.md`, scattered root `.md`/plan/spec files, and core code entry points. Never summarize from filenames or archive a document unread.
   - Inspect unpromoted session keepers (`~/.gemini/antigravity/brain/<conversation-id>/` excluding `.system_generated/` and `browser_sandbox/`, plus `scratch/` deliverables excluding `.gitkeep` and `*.backup`).
2. **Classify operational checklists vs. ticket boards:**
   - If legacy `*_tasks.md` files are actually operational runbooks or probe checklists (not the project's Living Ticket Board), plan to rename them to `docs/<prefix>_<topic>_notes.md` instead of merging them into `docs/<prefix>_tasks.md`.
3. **Present ONE batched approval plan (`AGENTS.core.md` §2, `20_documents.md` §2) — then STOP:**
   - Present a single concise table covering every planned action (never ask 12 sequential one-by-one archive questions):
     - **Structure & `git mv` moves:** Scattered root files/dirs and unpromoted session keepers into the 5 standard folders (`docs/`, `scripts/`, `src/`, `data/`, `scratch/`), companion visuals to `docs/mockups/`, evidence images to `docs/assets/`, and retired/superseded docs into `docs/archive/` (never root `_archive/`).
     - **Docs & scripts hygiene:** `docs/*.md` filename normalization (`<prefix>[_<topic>]_<type>.md`), v8.4.3 YAML frontmatter additions, `scripts/` `snake_case` renames + `Expects:`/`Writes:` headers, and internal import / relative Markdown link updates.
     - **Continuity consolidation:** Exact sources feeding `docs/<prefix>_spec.md`, `docs/<prefix>_handoff.md`, and `docs/<prefix>_tasks.md`.
     - **Commit sequence (`N8`):** Keep encoding/mojibake repairs in their own separate commit before content consolidation; for large multi-concern upgrades, log the phases as `A#` tickets in `docs/<prefix>_tasks.md` and execute one concern per commit.
   - **Wait for explicit user approval before modifying any file.**

---

## Stage 3 — Execute Concerns & Synthesize Continuity Trio 🛠️

Execute the approved plan in clean, single-concern commits (`N8`; never run a prose-rewriting script on source documents per `N3`):

1. **Preflight init & safety (if pre-git or missing scaffold):**
   - Apply approved `.gitignore` rules first, then `git init -b main` (if needed) and create any missing standard folders + `.gitkeep` files (`docs/`, `scripts/`, `scratch/`, `data/`, `src/`). If this repo was pre-git, commit the untouched baseline first so `--check-upgrade <baseline>` has a clean reference hash.
2. **Isolate encoding/mojibake fixes (if any):**
   - Repair any encoding/mojibake defects in their own dedicated commit before content edits (`N8`).
3. **Relocate, normalize, & update links/imports:**
   - Execute approved `git mv` moves (preserving history), normalize `docs/*.md` frontmatter and `docs/mockups/` / `docs/assets/`, update `scripts/` names and `Expects:`/`Writes:` headers (keep runtime/version statements in script headers consistent with `docs/<prefix>_spec.md` — do not invent conflicting version requirements), and update all affected imports and relative Markdown links. On archived files, change only `status: active` → `status: superseded` (keep original `updated` and `r_id`); never convert existing Markdown tables into bullets (preserves columns such as `Tool`). Read each archived doc once in Stage 2 (to audit open items per U1), then do not re-read its full body in Stage 3 just to flip `status: active` → `superseded` (use `20_documents.md` §1's large-file range rule if needed).
4. **Synthesize the canonical continuity trio:**
   - **`docs/<prefix>_spec.md`:** Synthesize an accurate master Project Specification stating **shipped behavior only** (Purpose & Users, Components & Data Flow, Interfaces & Hard Constraints, Non-Goals, **`## Sources`** citing every code entry point and every consolidated/archived doc, and **`## Changelog`**; zero `<describe...>` placeholders). Tag planned items `[Planned · Slice N]` or keep them in `_plan.md`, and verify every number and behavior against code or disk — never against comments.
   - **`docs/<prefix>_handoff.md`:** Upgrade/merge to the 9-key Option 2+ schema (`## Current State` with `Goal / State / Files / Next step / Blocked by / Do not`, `## Locked Decisions`, `## Corrections`). Record `baseline_sha` in `State` (and include merging into `main` in `Next step` if running in a worktree). Preserve every historical decision and correction row verbatim from legacy handoffs, `*_corrections.md`, and `*_decisions.md` files; tag replaced decisions `[SUPERSEDED by YYYY-MM-DD]`.
   - **`docs/<prefix>_tasks.md`:** Merge and triage root `backlog.md`, duplicate ticket boards, and open tasks against disk into one Living Ticket Board (`spec: docs/<prefix>_spec.md`, `## Original Spec Tickets`, `## Approved Mid-Build Additions`, `## Parked Ideas`). Carry every `| Open |` table row, `- [ ]` item, and parked idea from `docs/archive/` and every doc about to be archived into `_tasks.md` under its original ID; preserve every unresolved backlog item verbatim under `## Parked Ideas`. Never mark a doc `status: superseded` while it still holds open items that are tracked nowhere else. Then `git mv` retired files into `docs/archive/` (changing only `status: superseded` on archived docs; keep original `updated` and `r_id`).

---

## Stage 4 — Prove Parity, Zero Loss, & Commit (`N4`) ✅

1. **Re-run tests, repo validators, & syntax check:**
   - Re-run the baseline smoke test and any repo-owned validator scripts (`code` repos) and confirm zero regressions (`N4`).
2. **Prove pre-commit conformance & zero loss:**
   - `python ~/.gemini/scripts/validate_pass.py --check-project <path> --allow-dirty` → must exit `0 FAIL`.
   - `python ~/.gemini/scripts/validate_pass.py --check-upgrade <baseline-sha> <path>` → must exit `0 FAIL` (proves zero baseline files were deleted, every archived `.md` doc is cited in `## Sources` or `_handoff.md`, and zero backlog items, open `*_tasks.md` tickets, or decision/correction rows were lost).
   - **Spot-check ~10 spec claims against code/disk:** Before committing, sample about 10 concrete claims in `docs/<prefix>_spec.md` against `file:line` using targeted search or short line ranges (not full-file dumps, so this does not fight U7) and list the checked `file:line` results under `Verified`.
3. **Commit locally:**
   - Stage and commit locally (`chore: upgrade <project> to Contract v8.4.3 parity`) using prefix-matchable git commands (`60_multi-agent.md` §7). Never push unannounced.
4. **Remote & announced push check (`N11`):**
   - If `origin` remote is missing, stop with a `### [DECISION NEEDED]` prompt asking whether to run:
     `gh repo create <project> --private --source=. --remote=origin --push`
   - If `origin` remote exists, announce the push (`git push origin <branch>`) and ask the user for confirmation before pushing (`N11`); never push unannounced.
5. **Final bare parity check (`N4`):**
   - Run `python ~/.gemini/scripts/validate_pass.py --check-project <path>` (or with `--allow-no-remote` only while waiting on remote confirmation) and paste the verbatim `0 FAIL` output.

---

## Output Rules

1. **Manual only (`disable-model-invocation: true`).** Run only when explicitly invoked via `/upgrade_project`.
2. **Never archive unread or drop content (`N3`, `N5`, `N10`).** Every legacy open item (`| Open |` row, `- [ ]` item, backlog item, or parked idea) and decision/correction row must survive verbatim and pass `--check-upgrade <baseline-sha>`.
3. **Batched approval before moves (`AGENTS.core.md` §2).** Never edit or move files before Stage 2's plan is approved.
4. **End with the 1-line `R##` footer (`AGENTS.core.md` §3b) —** include `Changed` and `Verified` (`--check-project`, `--check-upgrade`, and smoke test outputs) above it.
