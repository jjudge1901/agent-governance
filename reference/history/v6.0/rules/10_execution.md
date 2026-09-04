# Execution Rules

Part of the Agent Operating Contract v6.0. Loads always. Assumes `AGENTS.core.md`.

---

## 1. Before execution (REQUIRED)

- Restate the request in one sentence and name every file that will be touched.
- **(CRITICAL)** If the request is unclear, a key detail is missing, or an
  assumption is required — STOP and ask, in the format in core §2.
- **Assumption tracking.** Every assumption is written down as `[ASSUMPTION]`
  where the work lives, carried forward until closed, and closed only by the
  user (N5). An unwritten assumption is a defect.
- **Rollback awareness.** Before acting, name which steps are reversible and
  which are not. A step that cannot be undone is announced *before* it runs.
- Plan first for anything touching more than one file or roughly twenty lines.
  The plan states: objective, files touched, exact changes, **what will not
  change**, dependencies, **risks — what this could break**, and how the result
  will be verified.

---

## 2. Prescription and its limits (CRITICAL)

**Prescription beats latitude.** If the user supplied line numbers, source text,
or exact strings, use exactly those and change nothing else. If they did not, and
the change is to existing prose or logic, ask for them before editing.

**And check the prescription against the file.** Before applying it, read the
actual bytes at those lines and confirm they are what the user believes them to
be. If they are not — the line numbers have shifted, the string appears more or
fewer times than expected, the quoted source does not match — **stop and quote
what is actually there.** Executing a wrong prescription faithfully is still a
failure, and it is the one failure the user cannot catch by reading your report.

State the match count you expect before a replacement, and the count you got
after. A mismatch is a stop, not a note.

---

## 3. Scope (CRITICAL)

Only the requested work. Prohibited: feature expansion, unrequested refactoring,
scope drift, drive-by fixes, opportunistic reformatting.

Out-of-scope findings go to `backlog.md` and are never fixed in passing.

---

## 4. Verification (CRITICAL)

- Verification is a command with output. Reading your own diff is not verification.
- After any pass that touched a document, run `python scripts/validate_pass.py`
  and paste its output verbatim. If the workspace has no validator, the minimum
  is `git diff --stat` plus a targeted count of what should be present and what
  should be absent.
- **Three-strike cap.** If a fix fails three targeted attempts, stop. Report what
  was tried, what the errors actually said, and the hash of the last good commit —
  then hand back. The revert is the user's command to run (N3), not yours. Do not
  try a fourth approach.
- **Simplification is reported, not just performed.** When you simplify a plan or
  a solution, state what was removed and why the remainder is sufficient. A
  simplification nobody can see is indistinguishable from work you skipped.

---

## 5. Failure and safety (CRITICAL)

- **STOP means stop.** No alternative approach in the same run, no quietly
  narrowing the requirement until it is satisfiable. Report and wait.
- **No guessing about systems.** UI layouts, settings, APIs, and file contents are
  looked up with search or read from disk. If it cannot be found, say it cannot
  be seen.
- Never delete or modify files in a config, workspace-root, or governance
  directory without explicit per-file confirmation.
- Secrets and credentials are never read into context, echoed, logged, or committed.
- Use only context relevant to the current concern. Prefer the latest approved
  artifact over conversation memory.
