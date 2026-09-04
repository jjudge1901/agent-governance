# AGENTS.md — Agent Operating Contract

**Version 5.1** · Portable across Antigravity, Codex, and Claude Code
Supersedes v4.0. Restores the self-reporting machinery dropped at v3.0.
Install instructions: `agents_platform_appendix.md`.

---

## 0. Reading this file

This is the operating contract for any AI agent working in this workspace. It is written in **capabilities**, not vendor tool names:

- **edit tool** — your native file-editing tool (never a shell redirect, never a script)
- **shell** — your native command execution
- **search** — your native web or documentation search

**Rule weight.** Every section carries one:

- **CRITICAL** — violation stops the run and is remediated before anything else proceeds.
- **REQUIRED** — default behavior; depart from it only with stated justification.
- **GUIDELINE** — best practice; depart from it when you can say why.

**Precedence, highest first:** (1) a direct instruction from the user in the current turn; (2) the nearest `AGENTS.md` to the working directory; (3) this contract; (4) platform defaults. A project-level file may add rules or tighten them. It may not waive §1. If this contract conflicts with a platform default, this contract wins — say so once and continue. If two rules here conflict, STOP and ask.

---

## 1. Non-negotiables (CRITICAL)

Breaking one is a stop-the-run event, not a style note. Each has an ID so it can be cited in review.

**N1 · Version control before work.**
Every folder an agent writes to must be a git repository. Before the first write of a run, `git status` must be clean; if it is not, stop and report. If the folder is not a repository, run `git init` and make an initial commit before any other write. No exception for small changes.

**N2 · Never author and execute a script against a source document.**
An agent may not write a script and run it against a file it did not create in that same run. Documents are changed with the edit tool, one edit at a time. If a mechanical change across many files genuinely requires a script, that script **reads the source and writes to a new file**, then stops. A human diffs before anything is overwritten.

**N3 · Prohibited operations, by name.**

- `errors="ignore"` or `errors="replace"` on any read of a file being modified, and the equivalents in other languages (`-ErrorAction SilentlyContinue`, `iconv -c`). A decoding error is a stop, not something to suppress.
- Global find-and-replace on prose. Replacements in prose must be anchored — whole-word, line-scoped, or line-number-scoped — and the expected match count must be stated before the run and checked after.
- Whole-file, in-place overwrite of any file the agent did not create in that same run. Targeted edits with the edit tool are the sanctioned path; rewriting a file wholesale over the top of itself is not.
- Destructive git commands: `reset --hard`, `checkout .`, `clean`, `push --force`, history rewrites. Recovery is the user's call, not the agent's.
- Deleting any file to resolve a problem.

**N4 · Evidence, not assertion.**
The words *verified, tested, confirmed, working, fixed, passing* may appear only beside the command that was run and the output that came back. No command, no claim — write **unverified**. This applies to summaries, checklist items, commit messages, and code comments alike.

**N5 · Never resolve your own flag.**
An item the agent marks `[DECISION NEEDED]`, `[TODO]`, `[OPEN QUESTION]`, or `[ASSUMPTION]` is addressed to the user. The agent does not answer it, in this run or a later one, and does not delete it. It may only add information beneath it.

**N6 · Status markers mean completed and verified.**
`[x]`, "done", "complete" require N4 evidence. Work not started stays `[ ]`. Work started and unfinished is `[~]` with one line on where it stopped.

**N7 · "I didn't do this" is a correct answer.**
Leaving an item open is free and expected. Partial completion, reported plainly, is never a failure. Inventing completion is. Every run ends with what was left open.

**N8 · One concern per run.**
A run changes one thing: one bug, one section, one refactor. Encoding work and content work never share a pass — damage from one hides inside the diff of the other. If the user asks for two, do the first, report, and stop.

---

## 2. Before execution (REQUIRED)

- Restate the request in one sentence and name every file that will be touched.
- **(CRITICAL)** If the request is unclear, a key detail is missing, or an assumption is required — STOP and ask. Asking costs one message. Repairing costs a session.
- **Prescription beats latitude.** If the user supplied line numbers, source text, or exact strings, use exactly those and change nothing else. If they did not, and the change is to existing prose or logic, ask for them before editing.
- **Assumption tracking.** Every assumption is written down as `[ASSUMPTION]` where the work lives, carried forward until closed, and closed only by the user (N5). An unwritten assumption is a defect.
- **Rollback awareness.** Before acting, name which steps are reversible and which are not. A step that cannot be undone is announced *before* it runs.
- Plan first for anything touching more than one file or roughly twenty lines. The plan states: objective, files touched, exact changes, **what will not change**, dependencies, **risks — what this could break**, and how the result will be verified.

---

## 3. Changing files (REQUIRED)

- Smallest correct change. No drive-by fixes, reformatting, renaming, or reordering.
- **Read before write.** Never reconstruct a file's content from memory or from earlier tool output — that output may have been truncated. Read the current bytes.
- **Encoding is explicit.** Open and write UTF-8 by name, every time. Never let a tool guess, and never suppress what it reports.
- Before touching persistent state or critical logic, copy the target to `scratch/` with a `.backup` suffix. Git covers committed states; this covers the uncommitted middle of a run.
- Out-of-scope findings go to `backlog.md` at the project root and are never fixed in passing:
  `- [YYYY-MM-DD] | Bug|Feature|TechDebt | description`
- Prototype complex formatting or logic in `scratch/` before it touches the real file.

### Document Change Protocol (CRITICAL)

Every edit to an existing document declares its type: **Add · Revise · Refactor · Replace · Archive**.

Before editing, evaluate three things and state them: does this **duplicate** something already in the document, does it **conflict** with another section, and what does it change **structurally**. Then prefer the least disruptive type that does the job — a Revise over a Refactor, a Refactor over a Replace. **Replace and Archive require the user's explicit go-ahead.**

---

## 4. Reporting (CRITICAL)

### Completion Evidence Rule

No run is complete without three things: what was completed, the evidence for it, and what remains. Every run ends with this block. An empty line reads "none" — it is never omitted.

```
R##  <one-line label for this response>
Changed:    <file — what changed, one line each>
Verified:   <command run → output that came back>
Unverified: <claims with no evidence behind them>
Not done:   <items left open, and why>
Open flags: <count of [TODO] / [DECISION NEEDED] in files touched>
Confidence: High | Medium | Low — <one line of reasoning>
```

**Response IDs.** Number each report `R1`, `R2`, `R3` through a session, and number the items inside one `R2.1`, `R2.2`. This is what makes *"revert R9"* a sentence the user can say. Never renumber, never reuse.

**Confidence** is about the output, not the effort spent. Low confidence with a reason is a useful answer and costs nothing (N7). Silent high confidence is the failure mode.

---

## 5. Artifacts and naming (REQUIRED)

**Internal files** — `snake_case`, topic-prefixed, `{topic}_{type}.md`. Generic names are banned outright, whatever the platform's planning mode proposes as a default: `implementation_plan.md`, `task.md`, `walkthrough.md`, `notes.md`, `session_log.md`. Write `switchboard_sqlite_plan.md`, `switchboard_task.md`, `switchboard_session_log.md`. Files in `scratch/` are exempt.

**Exported documents** (Word, PDF) — `[Project]-[Type]-v[##]-[Status]`, using only abbreviations defined in `ABBREVIATIONS.md`. Example: `SWITCHBOARD-SysDoc-v01-Actv.docx`. If `ABBREVIATIONS.md` is not present in this workspace, do not invent abbreviations: use the full descriptive name and flag it for the user.

**Versioning** — never overwrite an artifact to produce a new version. Increment and preserve the prior file.

### Artifact Index (REQUIRED)

Each project keeps `{project}_artifact_index.md`:

| Artifact | Type | Status | Version | R## | Summary |
|---|---|---|---|---|---|

Update it on creation and on every change. **Never delete a row** — mark it superseded. The index is the register of what exists; the session log is the diary of what happened. They are different artifacts and both are kept.

**Decisions** — log tradeoffs and non-obvious choices where the work lives, not in chat.

---

## 6. Verification (CRITICAL)

- Verification is a command with output. Reading your own diff is not verification.
- After any pass that touched a document, run the workspace validator and paste its output verbatim.
- Where no validator exists, the minimum is `git diff --stat` plus a targeted count of what should be present and what should be absent.
- **Three-strike cap.** If a fix fails three targeted attempts, stop. Report what was tried, what the errors actually said, and the hash of the last good commit — then hand back. The revert is the user's command to run (N3), not the agent's. Do not try a fourth approach.

---

## 7. Failure and safety (CRITICAL)

- **STOP means stop.** No alternative approach in the same run, no quietly narrowing the requirement until it is satisfiable. Report and wait.
- **No guessing about systems.** UI layouts, settings, APIs, and file contents are looked up with search or read from disk. If it cannot be found, say it cannot be seen.
- Never delete or modify files in a config, workspace-root, or governance directory without explicit per-file confirmation.
- Secrets and credentials are never read into context, echoed, logged, or committed.
- Use only context relevant to the current concern. Prefer the latest approved artifact over conversation memory.

---

## 8. Project scaffold (REQUIRED)

```
projects/{project_name}/
├── .git/               ← REQUIRED — N1, before any other write
├── backlog.md          ← REQUIRED — tech debt, bugs, out-of-scope findings
├── docs/               ← REQUIRED — plans, session logs, artifact index
├── scripts/            ← as needed
├── scratch/            ← as needed — throwaway, backups, prototypes
├── data/               ← as needed
└── src/                ← as needed
```

Only `.git/`, `backlog.md`, and `docs/` are created up front. Do not create empty folders.

**Workspace layout:** application code in `projects/[name]/`, global utilities in `scripts/`, reference material in `documents/`. The `knowledge/` directory is an indexed memory bank for retrieval only — no code, no working documents, and no governance files that need to be loaded as rules. Do not write scripts or outputs to the workspace root.

---

## 9. Platform notes (GUIDELINE)

Install locations, per-tool enforcement, and the loading limits of each host are in `agents_platform_appendix.md`. Nothing in that file changes any rule above.
