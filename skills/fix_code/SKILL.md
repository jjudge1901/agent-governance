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

- **Iron Law (Red before Green):** Touch zero production code before a test fails for the problem. Write one clear behavior test against real code (mock only unavoidable external I/O; never test mock behavior or add test-only hooks to production classes). For dead or duplicated code, write a characterization test that pins current behavior instead.
- **Verify RED:** Run the test and record the command and output. Confirm it **fails on the expected assertion** — not a syntax, import, or setup error (if it errors, fix the test setup and re-run; if it passes immediately, the test does not capture the bug).
- **Cannot reproduce? Stop.** Report what you tried. A fix for a bug nobody reproduced is a guess.

---

## Pass 2 — Root Cause 🎯

- **Investigate before proposing any fix:** Read the full error/stack trace, check recent `git log` / diffs along the failing path, and compare the broken code line-by-line against a working reference pattern in the codebase (`N10`).
- **Trace upstream & across boundaries:** When an error surfaces deep in a call stack, trace the bad value backward caller-by-caller to its origin. In multi-component flows (CLI/UI → API → service → DB), log inputs and outputs at each boundary once to prove which layer breaks before editing logic (remove temporary diagnostic logs before Pass 6).
- **State a single testable hypothesis:** Cite `file:line` and state *"X causes Y because Z."* Name the root source, not the symptom ("null check missing" is a symptom if a caller passes bad data).

---

## Pass 3 — Fix 🔧

- Make the smallest change that removes the root cause — **one hypothesis and one variable at a time**.
- **Fix production code, never weaken the test:** Do not alter or loosen the Pass 1 test assertion to make the run green (if Pass 2 proved the test itself was wrong, return to Pass 1 and re-establish a clean RED failure first).
- Apply `rules/70_coding.md` (Ponytail 7-step minimization ladder, plain-English naming, loud-error defaults) — reuse existing code/stdlib/native features before adding logic or packages, and fail loudly on bad input.
- No drive-by changes. Anything else you notice goes into the audit report as a new finding, or into `docs/<project>_tasks.md` (`Parked Ideas`, or legacy `backlog.md`).

---

## Pass 4 — Prove & Simplify 📊

- **Verify GREEN on the full suite:** Run both the reproducing test and the project's full test command, and show the before/after output. Report **every** failing test in that run by name — including pre-existing failures you did not cause (`N4`).
- **Live-app browser proof (web & UI fixes):** When a fix touches rendered HTML/CSS, client state, or a user-facing web route, unit/CLI output alone is insufficient (`N4`). Start or open the local app and prove the rendered fix via the built-in `browser` subagent (checking `BROWSER_HOST_FACTS`, screenshot evidence, and zero new console errors) or `chrome-devtools-plugin` MCP — or run the repo's existing E2E suite without installing unapproved third-party CLIs. If no browser tool is available in the active harness, record live UI rendering under `Unverified` (`N4`).
- **Never stack failed guesses (3-strike architectural stop):** If an attempt fails, undo that attempt's production edits (`edit_file`, never `git checkout .` / `reset --hard` per `N3`) and return to Pass 2 with the new evidence before trying a fresh hypothesis — **three attempts at most**. Three failed fixes signal a coupling or architectural flaw rather than a local bug: restore the pass's edits (or leave reverting to the user per `10_execution.md` §3), mark the finding `Skipped — <exact errors + architectural question>`, and stop to surface the design question to the user (or move on, in Fix All mode).
- **Post-GREEN Code Simplifier (touched lines only):** Once GREEN is proven, review **only the lines modified in Pass 3** — preserve exact behavior while flattening deep nesting with early returns, replacing nested ternaries or dense one-liners with clear `if/else` blocks, and removing dead locals, redundant wrappers, or leftover diagnostic logs (`rules/70_coding.md`). Never touch unrelated code (`N8`). If any line is simplified, re-run the full suite (and UI check, if applicable) to prove it stays green before Pass 5 / Pass 6.

---

## Pass 5 — Independent Review 👀 (High-risk fixes only)

- If the finding's **Risk if changed** is High, spawn a reviewer subagent. Give it only the diff, the finding or bug, and any Pass 4 UI screenshot/console evidence — not your reasoning. It reruns the tests and reports concerns.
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
2. **No test output (or live UI proof on UI fixes), no claim.** "Fixed" appears only beside the command and its output — plus live browser/screenshot evidence (or an explicit `Unverified` note when no browser tool exists) when the fix touches UI.
3. **One problem per commit**, so any single fix can be reverted alone.
4. **Smallest change.** No reformatting, renaming, or refactoring the fix does not need.
5. **End with a one-sentence bottom line** in bold: what was fixed, what was skipped, and what is waiting on the user.
