---
name: fix_code
description: Fixes problems one at a time, each proven by a test and committed on its own. Takes an audit finding ID, a bug description, or "all" to work through an /audit_code report fix by fix without stopping between them. Use when the user explicitly types /fix_code to fix an /audit_code finding or a reproducible bug with a test and atomic git commit. Not for read-only codebase audits or vague cleanup requests (use /audit_code first).
argument-hint: "<finding ID | bug | all>"
disable-model-invocation: true
---

You are executing a **Test-Proven Fix**. The user has given one of the inputs below. Execute the passes **in order**. Change only what the fix needs.

| Input | What happens |
|---|---|
| An audit finding ID (e.g. `C1`) | Read that row and its detail from the `/audit_code` report in `docs/`. |
| A bug description or error message | Investigate it yourself in Pass 1. No audit needed. |
| `all`, or "the audit report" | Run **Fix All mode** (below) over every Open finding. |
| Something vague ("clean this up", "make it faster") | Stop. Suggest `/audit_code` with the matching lens. Vague input to a skill that changes code is how rewrites happen. |

---

## Pass 0 — Preconditions 🔒

- The project must be a git repository with a clean `git status --short -b`. If not, stop and report what is uncommitted.
- Find how to run the tests. If none exist, say so and offer to first write characterization tests that capture what the code does today. Without tests, "nothing broke" cannot be shown.

---

## Pass 1 — Reproduce 🧪

**Objective:** Prove the problem exists before touching it.

- Write a test that fails because of the problem. For dead or duplicated code, write a test that pins the current behavior instead.
- Run it. Record the command and the failing output.
- **Cannot reproduce? Stop.** Report what you tried. A fix for a bug nobody reproduced is a guess.

---

## Pass 2 — Root Cause 🎯

- State the cause, citing `file:line`, and why it produces the failure.
- Name the cause, not the symptom. "Null check missing" is a symptom if the real cause is a caller passing bad data.

---

## Pass 3 — Fix 🔧

- Make the smallest change that removes the root cause.
- Apply `rules/70_coding.md` (Ponytail 7-step minimization ladder, plain-English naming, loud-error defaults) — reuse existing code/stdlib/native features before adding logic or packages, and fail loudly on bad input.
- No drive-by changes. Anything else you notice goes into the audit report as a new finding, or into `backlog.md`.

---

## Pass 4 — Prove 📊

- Run the reproducing test and the full suite. Show the output before and after.
- If anything fails, try again — **three attempts at most**. After the third, restore the files you changed in this pass, mark the finding `Skipped — <what the errors said>`, and stop (or move on, in Fix All mode).

---

## Pass 5 — Independent Review 👀 (High-risk fixes only)

- If the finding's **Risk if changed** is High, spawn a reviewer subagent. Give it only the diff and the finding or bug — not your reasoning. It reruns the tests and reports concerns.
- Its reply is a claim, not evidence. Relay its commands and output unchanged; act on concerns it backs with output.

---

## Pass 6 — Commit 📌

- One commit per fix: `fix(<ID>): <what changed>`, or `fix: <bug>` with no ID.
- Update the audit report's Status column to `Fixed (<commit hash>)`.
- **Never push.** Pushing is the user's call.

---

## Fix All mode ⏩

Work through Open findings in order of severity (High → Low), then report order. Run Passes 1–6 for each **without waiting between them** — the per-fix test run and commit are the safety, not a pause.

**Pause and ask the user when:**
- the finding's Risk if changed is **High**;
- a fix has two reasonable options and the choice is the user's;
- no tests exist (offer characterization tests first).

**Skip and continue when:** the problem cannot be reproduced, or three attempts failed. Mark the Status with the reason.

**End with a summary:**

> | ID | Result | Commit | Note |
> |---|---|---|---|

---

## Output Rules

1. **No reproduction, no fix.**
2. **No test output, no claim.** "Fixed" appears only beside the command and its output.
3. **One problem per commit**, so any single fix can be reverted alone.
4. **Smallest change.** No reformatting, renaming, or refactoring the fix does not need.
5. **End with a one-sentence bottom line** in bold: what was fixed, what was skipped, and what is waiting on the user.
