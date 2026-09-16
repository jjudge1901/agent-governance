---
project: governance
topic:   edit-latency
type:    review
status:  active
version: "01"
created: 2026-09-16
updated: 2026-09-16
tool:    claude-code
r_id:    R11
---

# Why Document Edits Are Slow — Review

Two passes, run 2026-09-16:

- **A** — the live Antigravity meetings session (`antigravity/brain/c3caeb1f-…`), read
  from its transcript. Nothing in that folder was written.
- **B** — every clause in `AGENTS.core.md` and `rules/` that adds a step, a re-read, or
  a stop to a routine document edit.

**Bottom line:** today's slowness is mostly **not** the rules we already identified.
The biggest single cost was reading a Word document in eight pieces. The biggest risk
is that the session has run for 13 days, the core contract fell out of its context
on 2026-09-03, and the rules that protect the work have quietly stopped running while
the rules that cost time kept running.

---

## A. The live session

### Today's task

User request at 17:12 (step 923): apply the changes made in the Word doc to the
markdown spec. Result at 17:20 (step 964): three changes applied — a heading
renamed, a status changed, sections reordered.

| | |
|:---|:---|
| Wall time | **8m 09s** (489s) |
| Steps | 41 — 20 model steps, 19 tool calls |
| Tool runtime, summed from each result's `Created At → Completed At` | 159s |
| Model time, the remainder | ~330s ≈ 16.5s per model step |
| Changes delivered | 3 |

Model time per step is well under the ~40s measured on the original 24-minute pass.
Today's cost is in *what* the steps were, not how long each took.

### Where the time went

| Phase | Steps | Time | What happened |
|:---|:---|:---|:---|
| Read the rules | 925 | 14s | `view_file rules/20_documents.md` |
| **Read the Word doc** | 927–943 | **5m 20s (65%)** | **Eight** inline `python-docx` scripts against the same `.docx` |
| Find the headings | 944–945 | 24s | `findstr /n "^## "` |
| Edit and verify | 946–963 | 2m 11s | 3 separate edits, 5 re-reads, 1 backup copy |

**The eight Word-doc reads.** The first full dump came back `<truncated 317 lines>`.
The agent then ran the **byte-identical command again** (steps 927 and 929 — checked,
`True`), got the same truncation, and began paging: `[:120]`, `[:50]`, `[50:120]`,
`[120:210]`, headings only, `[58:72]`. Paging after truncation is correct under N10
("truncated output is not a read"). The duplicate is pure waste. The underlying
cause is tooling: there is no reusable reader that writes the document to a text file
the agent can page through with `view_file`, so it hand-wrote the same throwaway
script eight times. `40_workspace.md` §4 (script reuse) exists to prevent this, but
the project has no script inventory to check — already in `backlog.md`.

**A context-truncation stall sits inside that phase.** Step 935 is a `CHECKPOINT`:
"the earlier parts of this conversation have been truncated." The next model step
took **84s**, the longest in the task.

**Slow commands that should be instant.** `copy` took 12s (step 961) and `findstr`
took 19s (step 945). `findstr` was measured standalone at 0.03s and a PowerShell
spawn at 1.3s. The same `python-docx` script took 52s once and 2–3s later.
Variance like that points to waiting, not computing — most likely a per-command
approval prompt in Antigravity. **Unverified**: the transcript does not record why.

**The edits were not batched.** Three `replace_file_content` calls, each with
`AllowMultiple: false`, then five `view_file` re-reads. That is N2's "one edit at a
time" and `20_documents.md` §1/§4 working as written — the pattern Amendment 1 in
`docs/governance_v7-3-amendments_plan.md` targets. On a three-change task it cost
about two extra calls. On the original seventeen-change pass it was most of the time.

### The larger finding: a 13-day session has lost its contract

| | |
|:---|:---|
| Session span | step 0 on 2026-09-03 → step 964 on 2026-09-16 |
| User turns | 81 |
| Context truncations | **12** — the latest at step 935, today |
| `AGENTS.core.md` last read | **step 411, 2026-09-03** — seven truncations ago |
| `10_execution.md`, `30_artifacts.md` last read | step 1, 2026-09-03 |
| `validate_pass.py` runs | **0** in the whole session |
| Last `git` command | step 755 |
| Last commit in the session folder | **2026-09-03** |

`GEMINI.md` tells Antigravity to read `AGENTS.core.md` "before acting on the first
prompt of any session." It did, once. Each truncation replaces earlier context with a
summary, and the contract text does not survive that. `20_documents.md` is still
being followed because the agent re-reads it per task; the core is not.

**What that looks like on disk:**

- `git status` in the session folder shows `meetings_directors-managers-meeting_spec.md`
  **modified and uncommitted since 2026-09-03.** Thirteen days of drafting — including
  the 24-minute pass and today's section reorder — have no recovery point. N1 requires
  a clean tree before the first write; it has not been clean for thirteen days.
- **N1 cannot be satisfied in that folder anyway.** Antigravity's own logs
  (`.system_generated/…`) are tracked by the same repo and change on every step, so
  `git status` is never clean. An agent that obeyed N1 literally would stop on every
  task. This one appears to have stopped checking.
- The spec has no frontmatter and no revision history (`30_artifacts.md` §2, §3).
- The validator has never run on it.

**The asymmetry is the point.** The rules still running are the ones that cost steps
and are re-read per task: re-reads, single edits, backup copies. The rules that
lapsed are the ones that protect the work: commits, validation, revision history.
The session is paying the contract's price without getting its protection.

---

## B. Every clause that adds work to a routine edit

Contract files read from the repo; `install.py --doctor` → `[claude] 6 file(s) - all
match the repo`.

### Multipliers — cost scales with the number of edits

| Clause | What it adds per edit | Seen today |
|:---|:---|:---|
| **N2** "one edit at a time" | one tool call per change | yes — 3 calls, `AllowMultiple: false` |
| `20_documents.md` §1 read before editing | a read before each edit | yes — `findstr` |
| `20_documents.md` §3 declare type + three questions | a reasoning step per edit | not visible in the log |
| `20_documents.md` §4 / `10_execution.md` §2 match counts | a count before and after | yes — 5 re-reads |
| `30_artifacts.md` §2, §3 | frontmatter bump + revision-history row per change | **no — lapsed** |
| `30_artifacts.md` §4 | artifact-index update, **in a second file**, per change | **no — lapsed** |

### Fixed per-run overhead

| Clause | Adds |
|:---|:---|
| N1 | `git status`, stop if dirty (unsatisfiable in the session folder — see A) |
| `10_execution.md` §1 | restate the request, name files; **a plan for anything over one file or ~20 lines** |
| `10_execution.md` §4 | `validate_pass.py`, or `git diff --stat` plus counts |
| `20_documents.md` §2 | backup copy to `scratch/` — seen today, step 960 |
| `20_documents.md` §5 | grep for `@me:` at the start of every run |
| `30_artifacts.md` §6 | read the handoff's last entry; append one if unfinished; dates from `date` |
| `40_workspace.md` §3 | a backlog append per out-of-scope finding |
| core §3 | the `R##` report |

### Stops — each costs a round trip to you, the most expensive step there is

| Clause | Stops when | In the handoff's table? |
|:---|:---|:---|
| core §2, `10_execution.md` §1 | anything is unclear | — |
| **`10_execution.md` §2** | **the change is to existing prose and you did not give exact text or line numbers** | **no** |
| **`10_execution.md` §1** | **the change touches more than one file or ~20 lines → plan first** | **no** |
| N8 | two concerns in one request | yes |
| `20_documents.md` §3 | Replace or Archive | — |
| `20_documents.md` §5 | each `@me:` is a separate instruction | yes — Amendment 2 |
| `10_execution.md` §3 | 12 tool calls with no verified step (wander budget) | — |
| N11, `50_external.md` | irreversible or external action | — |

**Two stops were missing from the original diagnosis, and both fire on ordinary
drafting.** "Update the status section" names no exact text, so §2 says ask. A
section reorder is over twenty lines, so §1 says plan first — which in Antigravity
means Planning Mode and an approval. The 2026-09-11 T6 run showed the first one
directly: the agent refused an unspecified roles fix and asked instead.

**The wander budget is close to firing on document comparisons.** Today's Word-doc
phase ran ten tool calls before its first verified step. A longer document would
have hit twelve and forced a stop.

### A contract conflict

`40_workspace.md` §2 lists `antigravity/` as a system folder: "never create, edit,
move, or delete anything inside them." Antigravity keeps its own artifacts in
`antigravity/brain/<session>/`, and that is where the spec lives. **Every edit to the
meetings spec breaks §2 as written.** An agent can resolve that only by ignoring one
rule or refusing the task. Related to the existing backlog item on
`implementation_plan.md`.

---

## Recommendations, ranked by expected effect

Estimates are reasoned from the numbers above, not measured.

| # | Change | Contract change? | Why |
|:---|:---|:---|:---|
| 1 | **Start a fresh session per task**, carried by a handoff | none | Stops the context-truncation stalls (84s today) and puts the core contract back in context. The largest *safety* fix on this list |
| 2 | **A reusable document reader** — `.docx` to a text file the agent pages with `view_file` | none — a script, registered per `40_workspace.md` §4 | Today's biggest time cost: 5m 20s and eight commands, two identical |
| 3 | **Commit the meetings spec and ignore `.system_generated/`** in its session folder | none | 13 days of work with no recovery point; makes N1 satisfiable there. **Yours to do** — `40_workspace.md` §2 bars me from that folder |
| 4 | **Check whether Antigravity asks approval for every command** | none — a setting | `copy` at 12s and `findstr` at 19s are not shell cost. Unverified |
| 5 | **Amendment 1 (N2)**, already drafted | yes | Collapses the per-edit calls — small today, most of the original 24 minutes |
| 6 | **Amendment 2 (§5)**, already drafted | yes | The comment-per-instruction loop |

**Found, not proposed.** `10_execution.md` §2's ask-before-editing-prose, §1's
plan threshold, the `30_artifacts.md` per-change tax, and the `40_workspace.md` §2
conflict all add cost. Acting on any of them now would be scoping a third clause,
which is a kill criterion in the amendments plan. They are recorded here so the next
proposal starts from evidence.

The first four recommendations need no contract change at all.

---

## Method and limits

- Transcript read with `json.loads` line by line: 960 rows, 0 unparseable. Content was
  summarized by script and clipped for display — no row was printed in full.
- Timings come from each row's `created_at` and from the `Created At` / `Completed At`
  lines inside tool results. Resolution is one second.
- The session folder was only read: `git log`, `git status`, `ls`, `head`. No writes.
- Why commands waited is **not** in the transcript. The approval-prompt explanation is
  a hypothesis.
- One task is one sample. The 2026-09-10 figures (24 minutes, 35 steps) come from the
  handoff, not from this pass.

---

## Revision history

| Version | Date | Tool | R## | Change |
|---|---|---|---|---|
| 01 | 2026-09-16 | claude-code | R11 | Created — live-session latency analysis (A) and contract step inventory (B) |
