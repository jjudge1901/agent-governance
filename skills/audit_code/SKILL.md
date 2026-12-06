---
name: audit_code
description: Read-only audit of an existing codebase through one lens — general, crash, perf, structure, security, or all. Maps the code, finds problems with file:line and tool evidence, ranks them, and writes a report that /fix_code works from. Use when the user types /audit_code or asks to audit, review, or find bugs, crashes, performance bottlenecks, dead code, or security flaws in an existing repo. Not for fixing bugs or editing source code (use /fix_code).
argument-hint: "[path] [lens]"
---

You are executing a **Read-Only Code Audit**. The user has named a project (default: the current working directory) and optionally a lens. Execute all passes below **in order**. **Do not modify any file except the report.** Do not install anything without asking.

**Lens** — `general` (default) · `crash` · `perf` · `structure` · `security` · `all`.
With `all`, spawn one read-only subagent per lens, in parallel. Give each only the project path and its lens section from Pass 2 — never your own conclusions. Merge their findings, then run Pass 3 yourself.

---

## Pass 0 — Intake 📥

- If the project is not a git repository, stop and say so.
- If it has `docs/*_tasks.md`, `backlog.md`, a `*_handoff.md`, or a `*_artifacts_index.md`, read them first. Any finding already recorded there is marked **Known**, with where it is recorded.
- If the user described symptoms, use them. If the lens is `crash` and no symptoms were given, ask once — *when does it crash, what were you doing, any error messages or logs?* — and wait.

---

## Pass 1 — Map 🗺️

**Objective:** Understand the code before judging it.

- Start from entry points and build/package config.
- Name the components, what each is responsible for, and what depends on what.
- Trace the main data flow end to end: input → processing → storage → output.
- Find the test suite. If one exists, run it and record the command and its summary line.
- **Coverage:** list what you read fully, skimmed, and skipped. Unread code is not clean code.

---

## Pass 2 — Find 🔎

Detect the languages, then look for the following. Apply `rules/70_coding.md` (Ponytail 7-step minimization ladder, plain-English naming, loud-error defaults) when flagging unnecessary abstractions, extra dependencies, or silent exception swallowing. Where a tool is named, run it if installed and paste the relevant output; if it is not installed, say so.

| Lens | Look for | Evidence tools (by language) |
|---|---|---|
| `crash` | Unhandled errors, missing null/empty checks, resource leaks, race conditions, unchecked external calls. Link each to a reported symptom where possible. | Linters, type checkers, logs the user supplied |
| `perf` | Repeated work in loops, N+1 queries, needless re-rendering, blocking I/O on hot paths, memory growth. | Profilers (`cProfile`, browser devtools, `Measure-Command`). Unmeasured = **suspected**. |
| `structure` | Dead code, duplicated logic, tight coupling, mixed responsibilities, plus Martin Fowler's 10 code smells: (1) Long Function / Large Class, (2) Long Parameter List / Data Clumps, (3) Primitive Obsession, (4) Divergent Change, (5) Shotgun Surgery, (6) Feature Envy, (7) Message Chains / Middle Man, (8) Duplicated Code, (9) Dead Code / Speculative Generality, (10) Switch/Conditional Sprawl or Mutable Global State. | `vulture`, `knip`, `ts-prune`, `PSScriptAnalyzer`, compiler warnings. Grep each dead-code hit for callers; if dynamic use is possible, mark **likely dead**. |
| `security` | Injection, auth and access flaws, secrets in code, sensitive data exposure, vulnerable dependencies. | `pip-audit`, `npm audit`, `bandit`, `semgrep`. For a secret, cite the location only — never echo the value. |
| `general` | All of the above, at lower depth. | Whatever is installed. |

---

## Pass 3 — Verify ✅

**Objective:** Remove false alarms before the user sees them.

- For every **High** finding, re-open the cited lines and confirm the code says what the finding claims.
- With lens `all`, or more than five High findings, spawn a verifier subagent. Give it only the finding and the file path, and ask it to **refute** the finding. Its reply is a claim, not evidence — keep only findings it could not refute, and relay its commands and output unchanged.
- Downgrade or drop anything that does not survive.

---

## Pass 4 — Report 📄

Write the report to `docs/<project>_<lens>-audit_review.md` (project root if there is no `docs/`). Structure:

> ### Summary
> _three lines: overall state, biggest risk, recommended first fix_
>
> ### Coverage
> _read fully / skimmed / skipped; test command and result_
>
> ### Findings
> | ID | Lens | Severity | Finding | Evidence | Risk if changed | Status |
> |---|---|---|---|---|---|---|
>
> ### Detail — High severity only
> _per finding: evidence (quoted code or tool output), why it matters, and a fix plan — what changes, what must not change, how it will be checked (an existing test, or the test to write first)_

**Severity** — High: crashes, data loss, exploitable, or wrong output. Medium: measurable degradation in speed or maintainability. Low: cleanup.
**Risk if changed** — High: changes observable behavior or touches many files. Medium: one module. Low: local and contained. `/fix_code all` pauses on High.
**Status** — `Open`, or `Known — <where recorded>`. `/fix_code` updates this column to `Fixed (<commit>)` or `Skipped — <reason>`.
**IDs** — a lens letter plus a number: C1 crash, P1 perf, S1 structure, X1 security, G1 general. IDs are never reused.

---

## Output Rules

1. **No padding.** Report what you found. Three real findings is a complete report; never fill a quota.
2. **No citation, no finding.** Every row cites `file:line`.
3. **Say what you could not determine.** Do not infer behavior you did not read or run.
4. **No changes.** No code edits, no fixes, no installs without asking. The report is the only write.
5. **End with a one-sentence bottom line** in bold: counts by severity and the ID to fix first (e.g. ***"2 High, 5 Medium, 3 Low — start with C1."***).
