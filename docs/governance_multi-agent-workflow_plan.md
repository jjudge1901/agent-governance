---
project: governance
topic:   multi-agent-workflow
type:    plan
status:  draft
version: "08"
created: 2026-09-30
updated: 2026-10-02
tool:    claude-code
r_id:    R27
---

# Multi-Agent Workflow: Antigravity + Claude Code + Cowork + Codex

## Objective

This document helps a single user work consistently across multiple AI agent
tools. It is meant to:

1. **Define the workflow** — who does what, in what order, and where work lives.
2. **Document repeatable elements** — copy-paste prompts, session checklists, and
   the rules that stay the same every time.
3. **Act as a consistency checklist** — so you can tell when a result went wrong
   and which step was missed.

Everything below exists to protect that. A rule that does not serve it is ceremony.

**And this document is for you, not for the agents.** The agents get the contract —
`AGENTS.core.md` and `rules/` — loaded automatically every session. This is the page
you check against until the habit forms: what to say when you start, what to say when
you stop, and what a correct result looks like so you can tell when one went wrong.
The copy-paste lines are in "Day to day" below.

## The problem, as measured

Four AI agent tools. None can see the others — not each other's screens, not
each other's history. The only thing they share is the file system (or, for cloud
tools, whatever folders you connect).

Antigravity and Claude Code run on this machine, in the same folders, so they share
files instantly. Codex (ChatGPT) has local file access and GitHub integration, so it
can read and write to your repos. Cowork runs in Anthropic's cloud and shares nothing
unless you connect a folder.

What has actually gone wrong, with evidence:

| What happened | Evidence |
|:---|:---|
| Cowork wrote into `knowledge/` and `.agent/`, duplicated outputs across two folders, could not clean up | `docs/governance_tool-workflow_spec.md`; 29 files quarantined, 2026-09-04 |
| A document was written into a conversation-scoped folder no other session could find | `antigravity/brain/` holds 137 session folders; this plan was in one of them |
| 13 days of drafting with no commit, so no version to go back to | meetings spec, last commit 2026-09-03 until 2026-09-16 |
| One tool stated another tool's configuration and was wrong | Antigravity reported Claude Code had no rules hook; it has had one for weeks |
| A file was edited by a second tool while the first tool's work sat uncommitted | 2026-10-02, 100 insertions / 66 deletions, readable only because the prior state was committed |

**What has never happened: a merge conflict, or two tools editing the same file at
the same moment.** One person drives one tool at a time. The real failure is
uncommitted work getting tangled together, not simultaneous writes.

## The workflow — eight rules

Rules 1–5 cover working in one place. Rules 6–8 cover working across sessions and
across machines. This is the whole operative part; everything after it is reasoning
and reference.

**1. Work lives in `projects/<name>/`.**
Never in a tool's session folder, never loose in the workspace root. A session
folder is visible to one conversation and invisible to every other tool and every
later session. Each project's `docs/<project>_artifacts_index.md` is the register of
what exists — read it instead of asking where something is.

**2. Commit before you switch tools.**
Not to transfer anything — both tools already see the same files. Committing creates
a *before* picture. Without one, the next tool sees a file but cannot tell what just
changed in it. This is the single habit that prevents the only failure mode this
setup actually has.

**3. When you ask a tool to review, it reports. It does not edit.**
This is the one rule git cannot give you. A tool that "helpfully" fixes things while
reviewing hands you an opinion and a rewrite tangled together, and you cannot
separate them.

**4. Whoever started a file keeps editing it, unless you say otherwise.**
A default, not a fence — so you are not deciding routing every time. Override it
whenever you like; just say so out loud.

**5. Cowork writes only to its inbox, and nothing it produces counts until a tool
that can run commands has checked it.**
Cowork has no shell, no git, and cannot delete. It cannot verify its own work — only
claim. See the Cowork section below.

### What is deliberately *not* here

No branches. No pull requests between tools. No ownership transfer ceremony. No
approval gates beyond the ones you choose. Branching exists so several people can
change the same thing at once and merge later; you have one person and one folder,
so it would create the problem it is meant to prevent. Two machines do not change
this: you are not working in both at once, so there is nothing to merge — only
something to push before you leave and pull before you start.

---

## Sessions, handoffs, and the second machine

### Rule 6. One task per session

When you finish a thing and move to a different thing, start a new chat.

A long conversation fills up, and the tool summarises its own history to make room.
**Your rules do not survive that summary.** Measured: one Antigravity session ran 964
steps over 13 days with 12 truncations, and last read `AGENTS.core.md` at step 411 on
2026-09-03. From then on it was running on a three-week-old memory of the contract —
which is why it stopped committing and never ran the validator once.

Start a fresh session when:

- you are starting a genuinely different task
- the tool asks something you already told it
- it stops doing something it was doing earlier, such as committing
- you see a notice that the conversation was truncated

Starting fresh costs nothing provided a handoff was written — which is rule 7.

### Rule 7. Write a handoff whenever you stop

The format already exists in `30_artifacts.md` §6 — State / Next step / Blocked by /
Do not. What was missing is **when**. Write one:

- before ending a session with work unfinished
- before switching tools mid-task
- before leaving one machine for another
- before any pause longer than a coffee break

`[DECISION NEEDED]` flags are the other half of this: `AGENTS.core.md` §2 is the
format, N5 is the rule that no agent may answer or delete one. A handoff says where
the work stands; a decision flag says what is waiting on you.

### Rule 8. Two machines: commit, push, pull

Your chat history does not travel. Session folders do not travel. **The only thing
that crosses machines is what has been committed *and* pushed.**

| | |
|:---|:---|
| **Commit** | saves locally — invisible from the other machine |
| **Push** | uploads to GitHub — this is the step that makes it portable |
| **Pull** | downloads at the other end — do it before you start work |

Before leaving a machine: commit, write the handoff, push. At the other end: pull
first, read the handoff, then work.

The home machine needs the contract installed once — clone `agent-governance`, run
`python scripts/deploy_LLM_contract.py` — after which both tools there load the same rules.

### How a rule change actually reaches the tools

Rule 5a in `rules/60_multi-agent.md`, with the reasoning here.

Editing a rule in the repo changes nothing for anyone. Each tool reads its rules from
its own location, in its own shape, and `scripts/deploy_LLM_contract.py` is what puts
them there. Until it runs, the repo and the tools disagree and the tools win.

```
python scripts/build_agents.py            # merge the rules into AGENTS.md for Codex
python scripts/deploy_LLM_contract.py     # copy out to every tool found
python scripts/deploy_LLM_contract.py --check
```

The `--check` is the part that matters: it compares every installed copy against the
repo and fails if any has drifted. *"All installed copies match the repo"* is the only
evidence a rule change is live. Anything short of that is a claim (N4).

Why three destinations and three shapes:

| Tool | Reads from | Gets |
|:---|:---|:---|
| Claude Code | `~/.claude/rules/` | seven files copied in, imported by `CLAUDE.md` |
| Antigravity | `~/.gemini/GEMINI.md` | a managed block written between markers — text outside them is left alone |
| Codex | `AGENTS.md` | one merged file, operator-only sections stripped |

Two consequences worth knowing:

- **Never hand-edit an installed copy.** `~/.claude/rules/*` and the `GEMINI.md`
  managed block are overwritten on the next deploy. The script's own docstring says
  it: *"This copies outward; it never reads changes back in."* Edit the repo.
- **The same two commands set up a second machine** — clone, then deploy. There is no
  separate install path to remember.

> [!WARNING]
> **A project only travels if it is a git repo with a remote.** As of 2026-10-02,
> 9 of the 14 projects under `~/.gemini/projects/` are not git repositories at all,
> and one more has no remote. Those cannot reach a second machine and have no version
> history either. Logged in `backlog.md`.

---

## Day to day — what to actually say

Copy these. They exist so you do not have to remember the rules, only the sentences.

### Starting work on an existing project

There is no magic link between a conversation and a project. **The link is the first
sentence you say.** What makes one sentence enough is the project folder, the index
and the handoff.

**Claude Code** — open it in the project folder, or give it the path. It is bound to
whatever folder it was opened in.

**Antigravity** — paste this:

```
Work on the project at C:\Users\<user>\.gemini\projects\<name>\.
Read its docs/<name>_artifacts_index.md and the last entry of its handoff
before anything else.
```

The index says what exists. The handoff says where you left off. Together they
replace everything you would otherwise re-explain — but only if the last session
wrote a handoff, which is rule 7.

### Starting a new project

```
Create a new project called <name> under ~/.gemini/projects/,
following 40_workspace.md §1.
```

**What a correct result looks like** — exactly this and nothing more:

```
projects/<name>/
├── .git/          created and committed BEFORE anything else is written (N1)
├── backlog.md
└── docs/
```

No empty `src/` or `data/` folders. Those appear when something goes in them.

**Then give it a remote.** This is the step that has been missed nine times:

```shell
gh repo create <name> --private --source=. --remote=origin --push
```

Without a remote the project exists on one machine, with no backup and no way to
reach your other machine.

> [!WARNING]
> **If the tool writes any file before running `git init`, stop it.** N1 puts the
> repository first because a file written before the first commit has no version to
> go back to. This is the single easiest thing to catch by eye.

### Ending a session

```
Commit what we did, write a handoff entry, then push.
```

Three things in one sentence, in that order. Commit saves locally, the handoff is how
the next session knows where you stopped, and the push is what makes both of them
visible from your other machine.

### Switching tools mid-task

```
Commit before I switch over.
```

Both tools see the same files either way. The commit is what lets the next tool see
*what changed* rather than just the current state — which is the difference between
it reviewing your work and guessing at it.

### A quick self-check

If you are unsure whether you are doing this right, these four questions cover it:

1. Does this project have a `.git/` folder and a GitHub remote?
2. Did the last session end with a commit and a handoff?
3. Is the work in `projects/<name>/` rather than a chat-session folder?
4. Did I push before leaving this machine?

Four noes is the state most of your projects were in on 2026-10-02.

---

## What each tool actually is

Measured, not assumed. The capability claims in the original design were wrong and
are corrected here.

| | Shell | Git | Delete files | Loads your rules | Local files | GitHub |
|:---|:---|:---|:---|:---|:---|:---|
| **Antigravity** | yes, full | yes | yes | yes, via `GEMINI.md` | yes | yes (MCP) |
| **Claude Code** | yes, full | yes | yes | yes, via `~/.claude/` | yes | yes |
| **Codex** | [ASSUMPTION] yes | [ASSUMPTION] yes via GitHub | [ASSUMPTION] yes | **no — needs manual load** | yes | yes |
| **Cowork** | **no** | **no** | **no** | **no — cloud, manual only** | connected only | no |

Evidence: a single Antigravity session issued **209 `run_command` calls**, including
`git status`, `python -c`, `npx`, PowerShell cmdlets, `findstr`, `Copy-Item`, venv
activation, and `gh repo create`. That is a full shell.

[ASSUMPTION] Codex capabilities (shell, git, delete) are assumed based on the user's
report that it has local file access and GitHub integration. These have not been
verified with the evidence standard the table above applies to Antigravity.

**The real split is Cowork versus the other three.** Antigravity, Claude Code, and
Codex all have local file access and some form of shell, so dividing work between
them by "strength" routes work on assumptions nobody tested. Rule 4 divides it by
who started the file instead, which is a fact rather than a guess.

This also corrects `docs/governance_tool-workflow_spec.md` lines 25–26, which say
*"only Claude Code may say a thing is verified — it is the only tool with a shell."*
The second half is false. The principle survives in a better form: **a claim needs
the command and its output beside it, whoever makes it** (N4). Cowork is excluded not
by rank but because it cannot run a command at all.

---

# Background and superseded reasoning

Everything from here down is the original capability-based design, kept for the
reasoning rather than as instructions. **The eight rules above are what to follow**, and `rules/60_multi-agent.md` is the
copy the tools actually load.
The RACI matrix and the six-phase cycle below assign work by tool strength, which
the table above shows is not a real distinction between Antigravity and Claude Code.

---

## Responsibility Matrix (RACI) — superseded, see rule 4

### Comparative Strengths

| Strength area | Antigravity | Claude Code | Cowork |
|---|---|---|---|
| Multi-file orchestration, subagents, parallel ops | ★★★ | ★ | — |
| Tool ecosystem (MCP, GitHub, web, browser, science) | ★★★ | ★ | ★ |
| Automation, scripting, scheduled tasks | ★★★ | ★★ | — |
| Codebase-wide research & search | ★★★ | ★★ | — |
| Long-form prose with internal consistency | ★★ | ★★★ | ★★ |
| Governance / contract authoring | ★★ | ★★★ | — |
| Flowcharts & visual diagrams | ★★ | ★★★ | ★★ |
| Adversarial review & gap-finding | ★★ | ★★★ | ★★ |
| Code writing (Python, JS, etc.) | ★★★ | ★★★ | ★★ |
| Web research & long unattended tasks | ★★ | ★ | ★★★ |
| Shell / git / verification | ★★ | ★★★ | — |

> [!WARNING]
> Cowork runs in Anthropic's cloud. It has **no shell, no git, and no local config**.
> It cannot run `validate_pass.py` or any check. Under N4, it therefore **cannot
> verify anything, ever** — any claim of "verified" from Cowork is an N4 violation
> by construction. See [`governance_tool-workflow_spec.md`](file:///C:/Users/<user>/.gemini/projects/agent-governance/docs/governance_tool-workflow_spec.md) §6 for the full damage report.

### RACI Assignments

| Activity | Antigravity | Claude Code | Cowork | You |
|---|---|---|---|---|
| **Technical planning & architecture** | **R**esponsible · Author | **C**onsulted · Review | **I** · May draft, never authoritative | **A**ccountable · Approve |
| **Governance / contract authoring** | **C** · Review | **R** · Author (co-created the existing rules) | — · No local config; cannot participate | **A** · Approve & merge |
| **Document authoring — prose-heavy** (specs, guides) | **C** · Review | **R** · Author (stronger internal consistency) | **C** · Draft to inbox; must be promoted | **A** · Approve |
| **Document authoring — technical** (task lists, logs) | **R** · Author | **C** · Review | **I** · May draft to inbox | **A** · Approve |
| **Plan review & gap analysis** | **I** · Receives findings | **R** · Identify gaps, risks, contradictions | **C** · Web research to support review | **A** · Decide |
| **Code writing** (scripts, configs, apps) | **R** · Primary author | **I** · Read-only unless delegated | **I** · May prototype in inbox; no shell to test | **A** · Approve |
| **Code review & validation** | **I** · Receives feedback | **R** · Review, test, flag | — · Cannot verify (N4) | **A** · Decide |
| **Flowcharts & visual diagrams** | **I** · Receives output | **R** · Author (delegated strength) | **C** · May draft; cannot test rendering | **A** · Approve |
| **Web research & long tasks** | **I** · Receives output | **I** · Receives output | **R** · Best at unattended web research | **A** · Decide what to promote |
| **Bug fixing** (in Antigravity-authored code) | **R** · Fix | **C** · Diagnose | — · No shell | **A** · Approve |
| **Bug fixing** (in Claude-authored work) | **I** | **R** · Fix own work | — · No shell | **A** · Approve |
| **Git commits** | **R** · After own work | **R** · After own work | — · No git | **A** · Can override |

**Key:** R = Responsible (does the work) · A = Accountable (approves) · C = Consulted · I = Informed · — = Cannot participate

---

## File Ownership Model — mostly superseded; rules 3 and 4 are what survived

### Rule: One Owner at a Time

Every file in a project has an **owner** — the agent currently authorized to edit
it. The owner is set by:

1. **Creation** — whoever creates a file owns it.
2. **Delegation** — you explicitly say *"Claude, take over X file"* or
   *"Antigravity, this is yours now."*
3. **Handoff** — an agent writes a handoff entry and the next agent reads it.

### What a Non-Owner Can Do

A non-owner agent **may**:
- Read the file
- Comment on it in chat or in `@me:` comments
- Suggest changes (as quoted diffs in chat, never in-place)
- Run validation commands against it
- Flag issues as `[TODO]` or `[DECISION NEEDED]` (appended, never edited in-place)

A non-owner agent **may not**:
- Edit the file content
- Rename, move, or delete the file
- Reformat or refactor the file

### Ownership by Default

| File type | Default owner | Rationale |
|---|---|---|
| Technical plans, task lists, logs, handoffs | Antigravity | Primary orchestration tool |
| Prose-heavy specs, guides, governance rules | Claude Code | Stronger internal consistency; co-authored existing rules |
| Scripts, code, configs | Antigravity | Primary coding tool; multi-file orchestration |
| Mermaid diagrams, flowcharts | Claude Code | Better diagram output |
| `cowork_inbox/` | Cowork | Its sandbox; promoted files change owner on promotion |
| `scratch/` files | Whoever created them | Disposable, low risk |

> [!NOTE]
> These defaults can always be overridden with an explicit delegation.
> The point is that *without* an explicit statement, each tool knows its lane.
> Governance rules always require your explicit approval before merge regardless
> of which agent authors them — high blast-radius.

---

## The Workflow — Step by Step — superseded, see the eight rules

### Phase 1: Plan (Antigravity leads)

```
You → Antigravity: "Plan the X feature"
Antigravity:
  1. Creates {project}_{topic}_plan.md
  2. Commits: "Add plan for X"
  3. Reports R## with the plan summary
```

### Phase 2: Review (Claude Code reviews)

```
You → Claude Code: "Review the plan at projects/{project}/{file}"
Claude Code:
  1. Reads the file (read-only)
  2. Returns feedback in chat:
     - Gaps found
     - Risks identified
     - Suggested changes (as quoted text, not edits)
  3. Does NOT touch the file
```

### Phase 3: Revise (Antigravity incorporates feedback)

```
You → Antigravity: "Incorporate Claude's feedback: [paste or summarize]"
Antigravity:
  1. Reads the file
  2. Makes targeted edits
  3. Commits: "Revise plan — address review feedback"
  4. Reports R##
```

### Phase 4: Execute (Antigravity builds)

```
You → Antigravity: "Build the thing per the plan"
Antigravity:
  1. Writes code/docs per plan
  2. Commits at each logical milestone
  3. Reports R## with verification evidence
```

### Phase 5: Validate (Claude Code tests)

```
You → Claude Code: "Validate the implementation at {path}"
Claude Code:
  1. Reads the code (read-only)
  2. Runs tests, linters, or validation scripts
  3. Reports findings as a list — does NOT fix anything
  4. If a fix is needed: describes it in chat for you to relay
```

### Phase 6: Fix (Owner fixes)

```
You → Antigravity: "Claude found X — fix it"
Antigravity:
  1. Reads Claude's finding
  2. Makes the targeted fix
  3. Commits & reports R##
```

---

## Delegated Authoring (Claude Carve-Outs)

For specific artifact types where Claude Code produces better results
(flowcharts, mermaid diagrams), use **explicit delegation**:

```
You → Claude Code: "Create a flowchart for X. Save to scratch/X_flowchart.md"
Claude Code:
  1. Creates the file (now owns it)
  2. Reports what was created

You → Antigravity: "Incorporate the flowchart from scratch/X_flowchart.md into the plan"
Antigravity:
  1. Reads the Claude-authored file
  2. Copies/embeds content into the plan (which Antigravity owns)
  3. Commits
```

> [!IMPORTANT]
> Claude writes to `scratch/` or a clearly designated output path — never
> directly into a file Antigravity owns. You (or Antigravity) then pull the
> content in.

---

## Cowork — Third Tool, Strict Sandbox

Cowork runs in Anthropic's cloud. It is useful for web research, long unattended
tasks, and first drafts — but it **caused the documented mess** that prompted the
[tool-workflow spec](file:///C:/Users/<user>/.gemini/projects/agent-governance/docs/governance_tool-workflow_spec.md)
(writing into `knowledge/` and `.agent/`, scattering duplicates, and leaving
damage it could not clean up).

### The one rule

**Nothing Cowork writes is authoritative until a contract-bound tool has
promoted it.** This is the rule the spec exists to enforce.

### Ownership constraints

- Cowork **owns** `~/Documents/cowork_inbox/` and nothing else on this machine.
- Cowork **does not** write into `~/.gemini/` — not `projects/`, not
  `knowledge/`, not `config/`, not `.agent/`.
- If Cowork needs to *read* a workspace file, connect that folder **read-only**
  for the one session and disconnect it afterwards.

### Promotion protocol (summary)

```
Cowork  ──drafts──>  cowork_inbox/drafts/  ──you read──>  promote?  ──> workspace
                             │                                 │
                             └── no ──> leave it; clear by hand ┘
```

1. Cowork writes to `cowork_inbox/drafts/` with the artifact header and an
   explicit `Unverified:` list.
2. You read it and decide.
3. Antigravity or Claude Code **promotes it** — verifies claims with real
   commands, renames to the artifact scheme, commits under N1.
4. You clear the inbox copy by hand.

Full protocol: [`governance_tool-workflow_spec.md` §7](file:///C:/Users/<user>/.gemini/projects/agent-governance/docs/governance_tool-workflow_spec.md).

## Handoff Protocol

When work needs to move between agents, the passing agent writes a handoff entry.
This is already defined in `30_artifacts.md §6`, reproduced here for quick reference:

```markdown
## R## — YYYY-MM-DD HH:MM — <tool>
State:      <where the work actually stands>
Next step:  <the single next action>
Blocked by: <open flags, or none>
Do not:     <anything the next agent must not touch, and why>
```

### The "Do not" Line Is the Fence

This is the critical line for preventing conflicts. Examples:

- `Do not: edit src/config.py — Antigravity is mid-refactor, lines 40-80 are unstable`
- `Do not: modify the RACI table — waiting on user decision`
- `Do not: touch flowchart.md — Claude owns this file`

---

## Quick-Reference Card

```
┌───────────────────────────────────────────────────────────────────────────────┐
│                          MULTI-AGENT WORKFLOW                                │
│                                                                              │
│  ANTIGRAVITY        YOU         CLAUDE CODE     CODEX        COWORK          │
│  ───────────       ─────       ──────────────  ──────       ────────         │
│  🔧 Code      ←──→👑 Decide←──→📝 Governance   🔧 Code      🌐 Research     │
│  📋 Tech plans     Route        ✏️ Prose docs   📊 Diagrams   ✍️ Drafts       │
│  🤖 Automate       Approve      🔍 Gap-find    🔍 Review     📥 Inbox        │
│  🔨 Fix (code)     Merge        📊 Diagrams    🧪 Prototype  ⏳ Long ops     │
│                                                                              │
│  THE FIVE RULES:                                                             │
│  1. Work lives in projects/<name>/                                           │
│  2. Commit before you switch tools                                           │
│  3. Review means report, not edit                                            │
│  4. Whoever started a file keeps editing it                                  │
│  5. Cowork writes to its inbox; nothing counts until checked                 │
│                                                                              │
│  NOT NEEDED: branches · pull requests · ownership transfers                  │
│                                                                              │
│  WHEN IN DOUBT: Ask. Don't edit.                                             │
└───────────────────────────────────────────────────────────────────────────────┘
```

---

## What This Does NOT Require

- ❌ Git branches for every task
- ❌ Pull requests between agents
- ❌ A shared database or state file
- ❌ Both agents running simultaneously on the same file

## What This DOES Require

- ✅ You say which tool does what
- ✅ Commits happen before you switch tools — the one habit that matters
- ✅ Review output stays in chat — never an in-place edit
- ✅ Project files live in `projects/<name>/`, registered in the artifacts index
- ✅ Nothing from Cowork counts until a tool that can run commands has checked it

> [!NOTE]
> Review output goes in **chat**, not into the file as an `@me:` comment. `@me:` is
> your channel — agents reply with `@agent` beneath yours and never author `@me:`
> themselves (`20_documents.md` §5). An earlier version of this list got that wrong.

---

## Implementation scope — decided 2026-10-06

**Option C.** The workflow lives in two places, by audience:

- `rules/60_multi-agent.md` — the eight rules, loaded automatically by every tool
  every session. This is what gets followed.
- `docs/governance_multi-agent-workflow_plan.md` — this file. The evidence, the
  reasoning, and the rejected alternatives. Reference, not instructions.

Closed by the user on 2026-10-06. The `[DECISION NEEDED]` flag that stood here was
removed on his explicit instruction — `AGENTS.core.md` N5 bars an agent from closing
one on its own, in this run or any later one.





---

## Revision History

| Version | Date | Tool | R## | Change |
|---|---|---|---|---|
| 01 | 2026-09-30 | antigravity | R1 | Created — multi-agent workflow plan |
| 02 | 2026-10-02 | antigravity | R2 | Revised RACI — Claude as co-author for governance & prose; added comparative strengths table; split document authoring by type; added plan review row; updated ownership defaults and quick-reference card |
| 08 | 2026-10-06 | claude-code | R27 | Fixed two stale pointers that said "five rules" when there are eight. Closed the Implementation Scope `[DECISION NEEDED]` on the user's instruction — decided as option C, the rules file for what gets followed and this plan for the reasoning. N5 bars an agent from closing a flag on its own, so the instruction is recorded in the section that replaced it |
| 07 | 2026-10-02 | claude-code | R26 | Added **How a rule change actually reaches the tools** — the `build_agents.py` → `deploy_LLM_contract.py` → `--check` cycle, why there are three destinations in three shapes, and the two consequences: never hand-edit an installed copy, and the same two commands set up a second machine. Mirrors new rule 5a in `rules/60_multi-agent.md` (contract v7.7) |
| 06 | 2026-10-02 | claude-code | R25 | Added **Day to day — what to actually say**: copy-paste lines for starting work on an existing project, creating a new one, ending a session, and switching tools mid-task, plus what a correct new-project result looks like and a four-question self-check. Stated in the purpose section that this document is a checklist for the user, not instructions for the agents — the agents load the contract automatically; this is the page to check against until the habit forms |
| 05 | 2026-10-02 | claude-code | R24 | Added the three missing rules: 6, one task per session (a 964-step session lost the contract after step 411 and stopped committing); 7, write a handoff whenever you stop — the format existed in `30_artifacts.md` §6, the trigger did not; 8, two machines — commit, push, pull, and the contract installed at both ends. Flagged that 9 of 14 projects under `~/.gemini/projects/` are not git repositories and cannot reach a second machine |
| 04 | 2026-10-02 | claude-code | R23 | **Rewritten around what the evidence supports.** Added a purpose line, replaced the problem statement with the five measured failures, and replaced the design principles with five operative rules: work lives in `projects/<name>/`, commit before switching tools, review means report not edit, whoever started a file keeps it, Cowork writes only to its inbox. Corrected the capability table — Antigravity has a full shell (209 `run_command` calls in one session, including `git`, `python`, `npx`, `gh repo create`), so the RACI matrix and six-phase cycle divide work on a distinction that does not exist; both are kept below as superseded reasoning rather than deleted. Noted that `governance_tool-workflow_spec.md` lines 25–26 are wrong for the same reason. Corrected the "review goes in `@me:` comments" line — `@me:` is the user's channel (`20_documents.md` §5) |
| 03 | 2026-10-02 | antigravity | R3 | Added Cowork as third tool — RACI column, strengths table, ownership row, Cowork section with promotion protocol, updated quick-reference card. Deleted resolved [DECISION NEEDED] re Claude Code instructions (already installed via install.py). Two gaps remain: path discipline, session boundaries |
