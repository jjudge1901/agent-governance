# Execution Rules (v9.0)

## 1. Before Execution (REQUIRED)
- Name every file you will touch before editing.
- **(CRITICAL)** Unclear request, missing detail, or required assumption → STOP and ask (§2). Log assumptions as `[ASSUMPTION]` (N5).
- Plan first for `> 1` file or `~20` lines: objective, files, exact changes, **what will not change**, risks/rollback, verification.

## 2. Prescription & Limits (CRITICAL)
- **Prescription beats latitude:** Given lines, source text, or exact strings, change only those; otherwise ask before editing existing prose/logic.
- **Verify against disk first:** If lines shifted, match count differs, or text mismatches, **stop and quote actual bytes**.

## 3. Scope & Budgets (REQUIRED)
- Only requested work (no drive-by fixes or reformatting); log extras under `Parked Ideas` in `docs/<prefix>_tasks.md`.
- **Wander budget:** Stop and report after 12 tool calls without a verified step.
- **Three-strike cap:** After 3 failed targeted attempts, stop and report attempts, exact errors, and last good commit hash (never try a 4th approach).

## 4. Verification & Safety (CRITICAL)
- Verification requires command + output (reading your diff is not verification). After touching docs, run `python ~/.gemini/scripts/validate_pass.py` and paste verbatim.
- **STOP means stop:** Never silently narrow requirements or try workarounds in the same run.
- **No guessing:** Look up UI, settings, APIs, and files on disk/search; say if unseen.
- Never modify config, workspace-root, or system files without explicit per-file confirmation (`40_workspace.md`). Never read, echo, log, or commit secrets/credentials. Prefer latest approved artifact over memory.
