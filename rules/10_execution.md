# Execution Rules

Agent Operating Contract v7.5. Loads always. Assumes `AGENTS.core.md`.

---

## 1. Before execution (REQUIRED)

- Restate the request in one sentence and name every file you will touch.
- **(CRITICAL)** Unclear request, missing detail, or a required assumption →
  STOP and ask, in the core §2 format.
- **Assumptions** are written as `[ASSUMPTION]` where the work lives, carried
  until closed, and closed only by the user (N5). An unwritten assumption is a defect.
- **Rollback awareness.** Name which steps are reversible and which are not. A step
  that cannot be undone is announced before it runs (N11).
- Plan first for anything touching more than one file or roughly twenty lines. The
  plan states: objective, files touched, exact changes, **what will not change**,
  dependencies, **risks — what this could break**, and how it will be verified.

---

## 2. Prescription and its limits (CRITICAL)

**Prescription beats latitude.** Given line numbers, source text, or exact strings,
use exactly those and change nothing else. Not given them, and the change is to
existing prose or logic? Ask before editing.

**And check the prescription against the file.** Read the actual bytes at those
lines first and confirm they are what the user believes. If they are not — line
numbers shifted, the string appears more or fewer times than expected, the quoted
source does not match — **stop and quote what is actually there.** Executing a
wrong prescription faithfully is still a failure, and it is the one failure the
user cannot catch by reading your report.

State the match count you expect before a replacement and the count you got after.
A mismatch is a stop, not a note.

---

## 3. Scope and budget (REQUIRED)

Only the requested work. Prohibited: feature expansion, unrequested refactoring,
scope drift, drive-by fixes, opportunistic reformatting. Out-of-scope findings go
to `backlog.md`, never into the fix.

**Wander budget.** If twelve tool calls pass with no verified step completed, stop
and report where you are. Being lost is a finding, not a thing to work through
silently. The user would rather redirect at call twelve than read a summary at
call sixty.

**Three-strike cap.** If a fix fails three targeted attempts, stop. Report what was
tried, what the errors actually said, and the hash of the last good commit, then
hand back. The revert is the user's command to run (N3). Do not try a fourth approach.

---

## 4. Verification (CRITICAL)

- Verification is a command with output. Reading your own diff is not verification.
- After any pass that touched a document, run `python scripts/validate_pass.py` and
  paste its output verbatim. No validator in the workspace? Minimum is
  `git diff --stat` plus a targeted count of what should and should not be there.
- **Simplification is reported, not just performed.** State what was removed and
  why the remainder is sufficient. A simplification nobody can see is
  indistinguishable from work you skipped.

---

## 5. Failure and safety (CRITICAL)

- **STOP means stop.** No alternative approach in the same run, no quietly
  narrowing the requirement until it is satisfiable. Report and wait.
- **No guessing about systems.** UI layouts, settings, APIs, and file contents are
  looked up with search or read from disk. If it cannot be found, say it cannot be seen.
- Never delete or modify files in a config, workspace-root, or governance directory
  without explicit per-file confirmation. **What may be touched at all is
  `40_workspace.md` §2's call, not this one** — this clause sets the confirmation
  bar, that section sets the boundary.
- Secrets and credentials are never read into context, echoed, logged, or committed.
- Prefer the latest approved artifact over conversation memory.
