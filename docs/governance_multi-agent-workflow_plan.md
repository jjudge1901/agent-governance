---
project: governance
topic:   multi-agent-workflow
type:    plan
status:  draft
version: "03"
created: 2026-09-30
updated: 2026-10-02
tool:    antigravity
r_id:    R3
---

# Multi-Agent Workflow: Antigravity + Claude Code + Cowork

## Problem Statement

You use two AI coding tools — **Antigravity** and **Claude Code** — across a
growing portfolio of projects. Today, both can edit the same files, leading to:

- Overwritten work and silent merge conflicts
- Lost context when re-explaining state to the second tool
- No clear record of which agent last touched a file or why
- Review feedback that accidentally becomes an edit

## Design Principles

1. **One owner per file at any moment.** The agent that created or was
   assigned a file is the only one who edits it until ownership is explicitly
   transferred.
2. **Review ≠ Edit.** An agent reviewing a file may comment, flag, and
   suggest — it never modifies.
3. **Handoff is a written record, not a conversation.** Context travels via
   the `handoff.md` file, not chat memory.
4. **Ceremony scales with risk.** A flowchart diagram in `scratch/` needs
   less process than a rewrite of a governance rule.
5. **Git is the safety net, not the workflow.** Commits gate irreversible
   moments, but daily coordination uses file-level ownership and handoff
   notes — no branching, no PRs for routine work.

---

## Responsibility Matrix (RACI)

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

## File Ownership Model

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

## The Workflow — Step by Step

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
┌──────────────────────────────────────────────────────────────────┐
│                     MULTI-AGENT WORKFLOW                         │
│                                                                  │
│  ANTIGRAVITY          YOU           CLAUDE CODE      COWORK      │
│  ───────────         ─────         ──────────────   ────────     │
│  🔧 Code       ←──→ 👑 Decide ←──→ 📝 Governance    🌐 Research │
│  📋 Tech plans       Route          ✏️ Prose docs     ✍️ Drafts   │
│  🤖 Automate         Approve        🔍 Gap-find      📥 Inbox    │
│  🔨 Fix (code)       Merge          📊 Diagrams      ⏳ Long ops │
│                                                                  │
│  RULES:                                                          │
│  1. One owner per file                                           │
│  2. Review ≠ Edit                                                │
│  3. Handoff before switching agents                              │
│  4. Claude writes to scratch/, you pull it in                    │
│  5. "Do not" line is the fence                                   │
│  6. Governance always needs your approval                        │
│  7. Nothing from Cowork is authoritative until promoted          │
│  8. Cowork writes to cowork_inbox/ ONLY                          │
│                                                                  │
│  WHEN IN DOUBT: Ask. Don't edit.                                 │
└──────────────────────────────────────────────────────────────────┘
```

---

## What This Does NOT Require

- ❌ Git branches for every task
- ❌ Pull requests between agents
- ❌ A shared database or state file
- ❌ Both agents running simultaneously on the same file

## What This DOES Require

- ✅ You route work explicitly ("Antigravity, do X" / "Claude, review Y")
- ✅ Agents declare ownership via creation or handoff
- ✅ Review output stays in chat or `@me:` comments — never in-place edits
- ✅ Commits happen before agent switches
- ✅ The `Do not` line in handoffs is honored

---

## [DECISION NEEDED] Implementation Scope

> Where should this workflow document live permanently?
>
> A) `projects/agent-governance/rules/60_multi-agent.md` — as a new governance
>    rule that both agents load automatically
> B) `projects/agent-governance/governance_multi-agent-workflow_spec.md` — as a
>    project-level spec, referenced but not auto-loaded
> C) Both — the spec for reference, plus a compact rule file that agents load
>
> If unanswered: B (least disruptive)





---

## Revision History

| Version | Date | Tool | R## | Change |
|---|---|---|---|---|
| 01 | 2026-09-30 | antigravity | R1 | Created — multi-agent workflow plan |
| 02 | 2026-10-02 | antigravity | R2 | Revised RACI — Claude as co-author for governance & prose; added comparative strengths table; split document authoring by type; added plan review row; updated ownership defaults and quick-reference card |
| 03 | 2026-10-02 | antigravity | R3 | Added Cowork as third tool — RACI column, strengths table, ownership row, Cowork section with promotion protocol, updated quick-reference card. Deleted resolved [DECISION NEEDED] re Claude Code instructions (already installed via install.py). Two gaps remain: path discipline, session boundaries |
