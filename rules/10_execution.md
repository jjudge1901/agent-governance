# Execution Rules

Contract v8.4.3 · loads always · assumes `AGENTS.core.md`.

## 1. Before execution (REQUIRED)
- Name every file you will touch before editing.
- **(CRITICAL)** Unclear request, missing detail, or required assumption → STOP and ask (`AGENTS.core.md` §2).
- Write assumptions as `[ASSUMPTION]` where work lives; only the user closes them (N5).
- **Rollback:** Name reversible vs. irreversible steps; announce irreversible steps first (N11).
- Plan first for `> 1` file or `~20` lines: objective, files, exact changes, **what will not change**, dependencies, **risks**, verification.

## 2. Prescription & limits (CRITICAL)
- **Prescription beats latitude:** Given lines, source text, or exact strings, change only those; otherwise ask before editing existing prose/logic.
- **Verify against disk first:** If lines shifted, match count differs, or text mismatches, **stop and quote actual bytes**. Match-count mismatch = stop (`20_documents.md` §4).

## 3. Scope & budgets (REQUIRED)
- Only requested work (no unrequested refactors, drive-by fixes, or reformatting); log extras in `docs/{project}_tasks.md` (`Parked Ideas`, or legacy `backlog.md`).
- **Wander budget:** Stop and report after 12 tool calls without a verified step.
- **Three-strike cap:** After 3 failed targeted attempts, stop. Report attempts, exact errors, and last good commit hash; never try a 4th approach (user reverts, N3).

## 4. Verification (CRITICAL)
- Requires command + output (reading your diff is not verification).
- After touching documents, run `python ~/.gemini/scripts/validate_pass.py` and paste verbatim (no validator? `git diff --stat` + targeted counts).
- Report simplifications/removals + why inline under `Changed` (core §3b).

## 5. Failure & safety (CRITICAL)
- **STOP means stop:** Never silently narrow requirements or try workarounds in the same run.
- **No guessing about systems:** Look up UI, settings, APIs, and files via search/disk; say if unseen.
- Never delete/modify config, workspace-root, or governance files without explicit per-file confirmation (`40_workspace.md` §2 sets boundary).
- Never read secrets/credentials into context, echo, log, or commit them. Prefer latest approved artifact over memory.
