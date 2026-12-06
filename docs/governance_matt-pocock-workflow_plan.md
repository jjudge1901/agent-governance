---
project: governance
topic:   matt-pocock-workflow
type:    plan
status:  active
version: "04"
created: 2026-12-03
updated: 2026-12-05
tool:    antigravity
r_id:    R2
---

# Unified `agent-governance` Revamp & Workflow Plan (`v04`)

## Progress Snapshot
- **Problem #1 (Output Noise & Jargon):** `[x]` **Done — Contract v8.3 shipped & pushed (`c93e49f`)** — always BLUF, Minto Pyramid, 80% ASD-STE100 + plain high-school English default, 1-line `R##` footer with real Confidence.
- **Problem #3 (Legacy Rule Bloat — including `N1`–`N11`):** `[x]` **Done — Contract v8.4 shipped & pushed (`56b8864`)** — `N1`–`N11` consolidated to 8 crisp walls (`N2` → `N3`, `N6`/`N7` → `N4`), `S1` plain 1-line yes/no vs. A/B/C `[DECISION NEEDED]`, YAML headers kept, `S4` deliverables-only `## Changelog`, optional `_artifacts_index`/`_scripts_index`, dropped `scratch/*.backup` in clean git repos and 5 routine edit labels, folded Parked Ideas into `*_tasks.md`, session-folder naming exemption, and Option 2+ decision lifecycle + project-aware Turn-1 intake.
- **Problem #4 (Handoff, Compaction, Scope Creep & Ticket Board):** `[x]` **Done — Hooks shipped (`cbeff54`), live `SessionStart` verified on Turn 1, and `docs/governance_tasks.md` dogfooded** (`SessionStart` + `PreInvocation` Python hooks, `handoff`/`aar` Option 2+ updates, and Living Ticket Board active).
- **Problem #2 (Chat Startup Speed):** `[ ]` **Open Flag** — partially solved by `SessionStart` hook; full plugin/startup-speed check queued after `#4` hooks.

---

## Locked `#4` Architecture (Option 2+ — Unified Continuity, Tickets & Hooks)

### 1. Living Ticket Board (`docs/<project>_tasks.md`)
- **One board per project** with **YAML header kept** (`project`, `topic`, `type: tasks`, `status`, `updated`, `spec`, `asana`).
- **Three clean lanes in one file:**
  1. **Original Spec Tickets (`T1..Tn`)** — planned slices with testable `Done When` checks and `[x] (<commit>)` status.
  2. **Approved Mid-Build Additions (`A1..An`, tagged `[ADDED · YYYY-MM-DD]`)** — captures good scope creep immediately without derailing the active commit (`N8`).
  3. **Parked Ideas (folded in)** — replaces separate `backlog.md` on new projects so parked ideas stay visible and can be promoted into active tickets anytime.
- **Master & Asana:** `docs/<project>_tasks.md` is the **master**; updates push **one-way to Asana** (via Claude Code's Asana MCP server imported into Antigravity — zero custom Python sync scripts).

### 2. Mid-Build Scope Creep & Auto-Capture
- **Strict 1-ticket-per-commit:** Never mix a new idea into the active ticket. Log it right away as `A# [ADDED]` (asking only *"next or end of queue?"*).
- **Auto-save decisions on commit:** When a ticket commits, update `*_tasks.md` and auto-append any settled `Locked Decisions` to `docs/<project>_handoff.md` so nothing is lost if `/handoff` is skipped.

### 3. Decision Lifecycle & Live Reload (`Option 2+`)
- **Where documented:** `rules/30_artifacts.md` §5 (shipped in v8.4), `skills/handoff/SKILL.md` Pass 3, `skills/aar/SKILL.md` Pass 4, and the `SessionStart` hook script.
- **Superseding decisions:** Tag the replaced row `[SUPERSEDED by YYYY-MM-DD]` and append the new row at the bottom with `Supersedes [YYYY-MM-DD]` (zero history loss).
- **Live reload in open chats:** Support `"re-read _handoff.md"` on command in any open chat; `/aar` Pass 4 reminds the user to run it if the main chat is still open.

### 4. Two Lightweight Python-Stdlib Antigravity Hooks (`hooks.json`)
- **`SessionStart` hook:**
  - Reads `workspacePaths` / `cwd` deterministically.
  - Inside a project folder: grabs `git status --short -b`, `Current State`, active `*_tasks.md` tickets, and the **last 10 active (non-`[SUPERSEDED]`) `Locked Decisions` & `Corrections`**, then prompts *"Quick chat, or continue working in `<project>`?"* (never asks *"which project?"*).
  - Outside a project folder: prompts *"Quick chat, which existing project, or new project?"*.
- **`PreInvocation` hook:**
  - Checks live `transcriptPath` file size before each turn and injects an early warning before compaction hits so you can wrap up the ticket, save decisions, and open a fresh chat.

---

## Remaining Implementation Sequence

1. **Build `#4` Hooks & Board Spine (Next):** Ship the `SessionStart` + `PreInvocation` hooks (`hooks.json` + Python stdlib scripts deployed via `deploy_LLM_contract.py`), update `skills/handoff/SKILL.md` and `skills/aar/SKILL.md` for Option 2+, and dogfood a plain `docs/<project>_tasks.md` board.
2. **Unify Skills & Interactive Flowchart (2 Focused Runs — "1-in, 0-bloat"):**
   - **Run A:** Upgrade `audit_code` (Martin Fowler 10 smells), `ambition_upgrade` (`grill` mode), and `eng_review` (Facts vs. Decisions, Prototype-before-Spec, `*_tasks.md` generation).
   - **Run B:** Ship manual-only `/build_slice` (1 ticket/chat + 2-axis fresh-context review), wire `handoff`, and update [governance_skills-router_notes.md](governance_skills-router_notes.md) + interactive HTML [governance_skills-router_mockup.html](mockups/governance_skills-router_mockup.html).
3. **Startup Speed (`#2`), Asana MCP Import & 2-Week Freeze:** Audit plugin load (60 science skills), import Claude Code's Asana MCP into Antigravity, park deferred items (`/wayfinder`, token-budget audit), and **freeze `agent-governance` edits for 2 weeks** to ship real deliverables.

---

## Changelog
- **2026-12-03 (`v01`–`v03`):** Drafted unified workflow plan, ran Steel & Straw Men review, and added Six Sigma Define guardrails.
- **2026-12-04 (`v04`):** Shipped Contract v8.3 (`c93e49f`) and v8.4 (`56b8864`), locked `#4` Option 2+ hooks and ticket-board architecture, and promoted plan into `docs/`.
