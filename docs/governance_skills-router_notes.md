---
project: governance
topic:   skills-router
type:    notes
status:  active
version: "03"
created: 2026-11-13
updated: 2026-11-24
tool:    antigravity
r_id:    R11
---

# Antigravity Skills & Capabilities Cheat Sheet

Use this router to pick the right capability in under 10 seconds and decide what is worth building as a custom skill. Keep it open beside chat and ask follow-up questions any time.

> [!IMPORTANT]
> **Testing your starting assumption ("there are lots of native skills I don't know about"):** Disk inspection found **74 `SKILL.md` files** plus **9 UI slash commands**, **but only 6 built-in skills are general user workflows**. The rest are your **9** custom skills, **51** domain plugin skills (`41` in `science` alone), **3** unmounted app skills, and **5** migration/background helpers you rarely or never call directly.

---

## 1. The 4 Layers People Call "Skills" (How Each Fires)

Antigravity separates **what you type (`/` menu)** from **what auto-loads (`SKILL.md` progressive disclosure)**. Confusing these layers is the #1 source of duplicate custom skills.

```mermaid
flowchart LR
    Prompt["Your Prompt or Goal"] --> Explicit{"Need hard UI gate or mode?"}
    Explicit -->|"Yes: type /command"| Slash["Layer 1: 9 UI Slash Commands"]
    Explicit -->|"No: describe task"| Auto["Progressive Disclosure Matcher"]
    Auto --> Custom["Layer 3: 9 Custom Skills (config/skills)"]
    Auto --> Builtin["Layer 2: 11 Mounted Built-in Skills"]
    Auto --> Plugins["Layer 4: 51 Plugin Skills (3 bundles)"]
```

| Layer | Count on Disk | How It Activates | Portable to Claude Code? | Key Rule of Thumb |
|:---|:---|:---|:---|:---|
| **1. Native UI Slash Commands** | `9` platform modes (not `SKILL.md` files) | **Manual only** — you must type `/plan`, `/grill-me`, `/boost`, etc. The agent can recommend them, never execute them for you. | **No** (Antigravity UI only; Claude Code has its own plan mode) | Reach for these when you want a **UI behavior change** (Proceed gate, interview mode, long unattended loop, browser mode). |
| **2. Built-in Skills** (`~/.gemini/antigravity/builtin/skills`) | `14` total (`11` mounted, `3` unmounted) | **Auto-triggered** when your prompt matches `description` (`automation` and `plugin` also expose `/automation` and `/plugin`). | **No** (bundled inside Antigravity) | **6** are everyday workflows; **2** (`swarm_monitor`, `swarm_narrator`) are internal worker plumbing — **never invoke them**. |
| **3. Your Custom Global Skills** (`~/.gemini/config/skills`) | `9` canonical skills | **Both** — type `/<name>` explicitly **or** let the agent auto-load `SKILL.md` when your task matches. | **Yes** — deployed 1:1 to `~/.claude/skills/` via [deploy_LLM_contract.py](../scripts/deploy_LLM_contract.py) | Put reusable, cross-tool engineering procedures here (`agent-governance/skills/`). |
| **4. Installed Plugin Skills** (`~/.gemini/config/plugins`) | `51` across 3 skill plugins (+ `agent-governance` rules plugin) | **Auto-triggered** on matching domain prompts (`chrome-devtools-plugin` = `6`, `mobbin` = `4`, `science` = `41`). | **No** (unless migrated/copied) | `science` hides **3 non-bio gems** you already own: `workflow-skill-creator`, `credentials`, and `uv`. |

*Note on **Native Subagents (`4`)**:* For a **single delegated task**, Antigravity uses built-in subagents (`research` for read-only codebase/doc sweeps, `browser` for live web UI flows, `image-generator` for media, `self` for isolated context) — you do not need `run-workflow` or `swarm` for single-agent delegation.

---

## 2. 10-Second Workflow Router (What to Use When)

Start at the top of the decision flowchart (or scan the lookup table below it) and pick the narrowest tool that matches your blast radius.

```mermaid
flowchart TD
    Start["What are you working on right now?"] --> Mode{"Starting point?"}

    Mode -->|"Brand-new project"| Fuzzy{"Idea still rough?"}
    Fuzzy -->|"Yes"| AU1["/ambition_upgrade (Cold / Kickoff Mode)"] --> KER["/eng_review (New Project Mode; runs steel_and_straw_men)"]
    Fuzzy -->|"No, clear specs"| KER
    KER --> CP["/create_project [name]"] --> SlicePlan["/plan per multi-file slice, then build"]

    Mode -->|"Feature or doc in existing repo"| Vague{"Prompt or design unclear?"}
    Vague -->|"Rough prompt"| AU2["/ambition_upgrade (Mid-Project Mode)"] --> Forks
    Vague -->|"Clear goal"| Forks{"Open design or multi-component arch?"}
    Forks -->|"Multi-component arch"| ER2["/eng_review (Mid-Project Mode)"] --> Scope
    Forks -->|"Open design choices"| GM["/grill-me (resolve 1-by-1)"] --> Scope
    Forks -->|"No"| Scope{"2+ files or 20+ lines?"}
    Scope -->|"Yes"| PlanCmd["/plan (Proceed gate)"] --> Hard
    Scope -->|"No, small edit"| Hard{"Gnarly bug or Strike 2?"}
    Hard -->|"Yes"| BoostCmd["/boost (deep reasoning)"] --> Wrap
    Hard -->|"No"| Exec["Execute directly"] --> Wrap

    Mode -->|"Buggy or fragile existing code"| Audit["/audit_code [path] [lens or all]"] --> Fix["/fix_code [ID or bug or all] (test + 1 commit/fix)"] --> Wrap

    Mode -->|"Standalone architecture or vendor choice"| SSM["/steel_and_straw_men (3-pass critique)"] --> LockDec["Log in _handoff.md Locked Decisions"] --> Wrap

    Mode -->|"Web, UI, or interactive visual"| UIBranch{"Which UI task?"}
    UIBranch -->|"Redesign screen"| Mobbin["mobbin: redesign-screen + search"]
    UIBranch -->|"Live web app flow"| BrowserSub["browser subagent or /browser"]
    UIBranch -->|"Perf, LCP, cookies, leaks, a11y"| DevTools["chrome-devtools-plugin (auto-loads)"]
    UIBranch -->|"Interactive chart or widget"| GenUI["generative_ui (or Mol* for 3D bio)"]

    SlicePlan --> Wrap{"Wrap-up, capture, or automate?"}
    Wrap -->|"Save chat workflow as skill"| WSC["workflow-skill-creator ('make this a skill')"]
    Wrap -->|"Recurring check or overnight loop"| AutoGoal["/automation (cron) or /goal (unattended N4 loop)"]
    Wrap -->|"Repeat bug, friction, or milestone"| AAR["/aar (2nd-window forensic review)"]
    Wrap -->|"End session or switch tools"| Handoff["/handoff (updates _handoff.md Current State)"]
```

| Workflow Moment | Reach For First | Type It or Auto? | Origin | When to Escalate / Pair |
|:---|:---|:---|:---|:---|
| **Sharpen a rough prompt, new idea, or mid-project upgrade** | `/ambition_upgrade` | Type `/ambition_upgrade` | Custom | Runs `Cold / Kickoff Mode` on new ideas and `Mid-Project Mode` (repo/handoff compound leverage) inside existing repos → pair with `/eng_review` or `/plan`. |
| **Resolve ambiguous design choices interactively** | `/grill-me` | Type `/grill-me` | Native Slash | Use for rapid 1-by-1 design alignment on *any* feature or doc. |
| **Architect & stress-test a new project or mid-project upgrade** | `/eng_review` | Type `/eng_review` | Custom | Runs `New Project Mode` (`0 → 1` → `/create_project`) or `Mid-Project Mode` (`1 → 2` blast radius + backwards compatibility) + `steel_and_straw_men` subagent review. |
| **Initialize or retrofit a project folder** | `/create_project <name>` | Type `/create_project` | Custom | Creates `.git/`, all 5 standard folders, `backlog.md`, `_handoff.md`, `_artifacts_index.md`, `_scripts_index.md`. |
| **Plan a multi-file(>20-line) code/doc change** | `/plan` | Type `/plan` | Native Slash | Generates a side-pane plan artifact with a **Proceed** approval gate before touching workspace code. |
| **Hard reasoning / architecture / gnarly bug** | `/boost` | Type `/boost` | Native Slash | Turns on deep multi-perspective thinking and stricter verification on complex engineering/research tasks. |
| **Adversarial critique of a specific proposal** | `/steel_and_straw_men` | Type or Auto | Custom | Runs strict 3-pass Steel-Man → Straw-Man → Synthesis on any plan or decision. |
| **Read-only codebase health/bug/security audit** | `/audit_code [path] [lens]` | Type `/audit_code` | Custom | Produces ranked `file:line` findings (`general`, `crash`, `perf`, `structure`, `security`, `all`). |
| **Fix bugs 1-by-1 with tests & atomic commits** | `/fix_code <id\|bug\|all>` | Type `/fix_code` | Custom | Works off `/audit_code` output or a standalone bug description; commits each `N4`-verified fix separately. |
| **Web UI automation / authenticated sites** | `browser` subagent or `/browser` | Just ask (or `/browser`) | Native | Delegate directly ("go to X and…"); for DevTools perf/LCP/a11y/cookies/leaks, `chrome-devtools-plugin` (`6` skills) auto-loads. |
| **Redesign a UI screen from real app patterns** | `redesign-screen` + `search` | Just share screen/code | `mobbin` Plugin | Finds shipped app patterns on Mobbin and outputs before/after + plain-English rationale. |
| **Interactive chart, diagram, or visual explainer** | `generative_ui` | Ask for interactive widget | Built-in Skill | Renders interactive HTML/JS widgets inline or as artifacts (use Mol* sidecar first for 3D biomolecules). |
| **Fan out scripted work across 10+ files/modules** | `run-workflow` | Ask for a workflow | Built-in Skill | Writes a Python orchestration script (`agent`, `parallel`, `pipeline`, `phase`). Deterministic & cheaper than `swarm`. |
| **Parallel multi-agent collaboration + peer check** | `/teamwork` or `swarm` | Type `/teamwork` | Native / Built-in | **Preview & quota-heavy.** Spawns multiple agents sharing a message board. |
| **Long unattended run (e.g., overnight)** | `/goal` | Type `/goal` | Native Slash | Pair with `N4` command-checked loops (`trap-suite` runs or `/fix_code all`) so completion is proven objectively. |
| **Recurring cron task or one-shot timer** | `/schedule` or `/automation` | Type `/automation` | Native / Built-in | Pair with recurring drift checks (`python scripts/what_changed.py` or `python scripts/deploy_LLM_contract.py --check`). |
| **Context window getting long / sluggish** | `/compact` | Type `/compact` | Native Slash | Summarizes and compacts conversation history (remember `60_multi-agent.md` §6: re-read `_handoff.md` before next edit). |
| **End session, switch to Claude Code, or 3-strike stop** | `/handoff` | Type `/handoff` | Custom | Updates `docs/{project}_handoff.md` (`Current State`) via system clock and prints a copy-paste resume prompt. |
| **Post-mortem a recurring bug, friction, or milestone** | `/aar` (vs. `/learn`) | Type `/aar` | Custom | Opens a 2nd window via `agentapi`, scans `transcript.jsonl`, and routes fixes to `_handoff.md`, `backlog.md`, or contract rules. |
| **Turn a workflow we just did in chat into a skill** | `workflow-skill-creator` | Say "make this a skill" | `science` Plugin | Already installed! Distills a completed multi-step chat interaction into a reusable `SKILL.md`. |
| **Ask how Antigravity, CLI, rules, or plugins work** | `antigravity-guide` + `agy-customizations` | Just ask | Built-in Skills | Reads offline AGY 2.0/CLI/SDK subdocs and customization precedence rules (`skills/`, `rules/`, `plugins/`, `hooks.json`). |

### 2a. 5 End-to-End Chaining Tracks (Step 1 → Step 5)

| Track / Scenario | Step 1: Frame | Step 2: Design or Audit | Step 3: Scaffold or Plan | Step 4: Execute | Step 5: Close Out |
|:---|:---|:---|:---|:---|:---|
| **A. New Project *(fuzzy idea)*** | `/ambition_upgrade` *(Cold / Kickoff)* | `/eng_review` *(New Project Mode; auto-runs `steel_and_straw_men`)* | `/create_project <name>` | `/plan` *(if Slice 1 is 2+ files)* → build Slice 1 | `/handoff` *(+ `/aar` on milestone or friction)* |
| **B. New Project *(clear specs)*** | *(Skip upgrade)* | `/eng_review` *(New Project Mode)* | `/create_project <name>` | `/plan` *(if Slice 1 is 2+ files)* → build Slice 1 | `/handoff` |
| **C. Feature / Doc in Existing Repo** | `/ambition_upgrade` *(Mid-Project Mode, optional)* | `/eng_review` *(Mid-Project Mode, if multi-component)* or `/grill-me` | `/plan` *(2+ files or ~20+ lines)* | Execute slice (`+ /boost` if hard) | `/handoff` |
| **D. Polishing / Buggy Existing Code** | *(Skip — start from code)* | `/audit_code [path] [lens \| all]` | *(Ranked report is the plan)* | `/fix_code <ID \| bug \| all>` *(test + 1 commit/fix)* | `/aar` *(if repeat bug)* → `/handoff` |
| **E. Standalone Architecture / Vendor Choice** | `/ambition_upgrade` *(optional)* | `/steel_and_straw_men` | Log choice in `_handoff.md` (`Locked Decisions`) | `/plan` → execute *(if code changes)* | `/handoff` |

> [!NOTE]
> **Ordering Rules (Never Double-Run):**
> - **`/eng_review` = Macro (architecture & blast radius)** — decides architecture, scope cuts, `What will not change`, and `First Slice` before code changes (`New Project Mode` once per new project; `Mid-Project Mode` for multi-component upgrades).
> - **`/plan` = Micro (once per multi-file slice)** — runs *after* `/eng_review` (and `/create_project` on new repos) on each slice (`2+` files or `~20+` lines). Never run `/plan` before `/eng_review`, and never run both `/ambition_upgrade` and `/deepen_project` on the same prompt.

### 2b. Copy-Paste Chaining Syntax & Folder Watchouts

When feeding an `/ambition_upgrade` output into `/eng_review` in a fresh chat, put `/eng_review` as **Token 1 on Line 1** and answer Pass 0's intake items inline so the skill skips Turn-1 `A/B/C` intake (`60_multi-agent.md` §1), skips Pass 0 questions, and enforces *"No code"* even if the pasted prompt says *"Design and build…"*:

```text
/eng_review
<paste Upgraded Request from /ambition_upgrade Pass 5>

Context (Pass 0):
- Problem & user (or outcome & what must not break in Mid-Project Mode): <1 line>
- Smallest useful version: <1 line>
- Stack / budget / deadline constraints: <1 line>
- 1-year scale (1 user vs. team): <1 line>
```

- **Parent-Repo Watchout (`Pass 6`):** `/eng_review` checks `~/.gemini/projects/<project>/`. If a sub-app (such as `Switchboard`) lives inside a differently named parent repo (such as `avtools`), open that parent workspace or state the repo folder name up front so Pass 6 finds `.git/` instead of scaffolding a duplicate folder.

---

## 3. Overlap & Collision Audit (Your 9 Custom Skills vs. Native)

Your custom toolkit is remarkably clean — **8 of 9 custom skills complement native commands rather than duplicating them**, with **1 true internal overlap** and **2 watch items**.

| Custom Skill(s) | Closest Native Capability | Verdict | How to Use Them Together |
|:---|:---|:---|:---|
| `ambition_upgrade` vs. `deepen_project` | *(Internal custom pair)* | **True Overlap (Retire 1)** | `ambition_upgrade`'s Depth pass already does what `deepen_project` does, plus Altitude/Range/Speed. Finish head-to-head test #2 in [backlog.md](../backlog.md#L125) and retire `deepen_project`. |
| `eng_review` | `/grill-me` + `/plan` | **Complementary Pipeline** | Use `eng_review` for macro architecture + adversarial subagent review (`New Project Mode` before a repo exists → `/create_project`; `Mid-Project Mode` for multi-component upgrades with blast-radius & compatibility checks). Use `/grill-me` + `/plan` for slice-level alignment and execution gates. *(Minor Pass 1 overlap with `ambition_upgrade` noted in `backlog.md`.)* |
| `aar` | `/learn` | **Different Scope & Portability** | `/learn` is a quick Antigravity-only memory shortcut for a single tip. `/aar` is forensic, evidence-traced, and routes rules into `agent-governance` so **Claude Code and Codex inherit the lesson too**. Default to `/aar` for contract/workflow fixes. |
| `steel_and_straw_men` | `/boost` | **Complementary** | `/boost` upgrades the model's live reasoning budget during execution; `steel_and_straw_men` forces a structured 3-pass adversarial critique document on a proposal. |
| `audit_code` + `fix_code` | *(No native equivalent)* | **Unique High-Value Pair** | Native Antigravity has no lens-ranked read-only auditor or 1-commit-per-test-proven-fix loop. **Watch item:** `fix_code` commits to git and skills can auto-trigger; keep invoking it explicitly (`/fix_code`) until `disable-model-invocation` behavior is `N4`-tested. |
| `create_project` + `handoff` | *(No native equivalent)* | **Essential Contract Spine** | Enforces your N1 git/5-folder scaffold and unified `docs/{project}_handoff.md` protocol across Antigravity + Claude Code + Machine #2. |

### 3a. Custom Toolkit CLI Signatures & Repo-Write Impact (`N1`)

Check the right-hand column before invoking a custom skill so you know whether `git status` must be clean (`N1`) and whether the skill commits or writes files:

| Command & Arguments | Writes to Repo? (`N1`) | What It Writes or Modifies |
|:---|:---|:---|
| `/ambition_upgrade <task>` | **No** (chat only) | Outputs upgraded prompt + skipped passes in chat; touches zero files. |
| `/deepen_project <task>` | **No** (chat only) | Outputs deepened prompt in chat *(candidate to retire after head-to-head #2)*. |
| `/steel_and_straw_men <proposal>` | **No** (chat only) | Outputs 3-pass Steel-Man → Straw-Man → Synthesis in chat; touches zero files. |
| `/eng_review <idea>` | **Design doc only** | Writes `docs/<project>_design_plan.md` (`New Project Mode`) or `docs/<project>_<topic>_plan.md` (`Mid-Project Mode`) + updates `_artifacts_index.md` after Pass 6 approval; writes zero app code. |
| `/create_project <name> [goal]` | **Yes (+ initial commit)** | Runs `git init`, creates 5 folders (`docs/`, `scripts/`, `scratch/`, `data/`, `src/`), starter `.md` files, and initial commit. |
| `/audit_code [path] [lens \| all]` | **Report only** | Read-only scan (`general`, `crash`, `perf`, `structure`, `security`, `all`); writes `docs/<project>_<lens>-audit_review.md`. |
| `/fix_code <ID \| bug \| all>` | **Yes (+ 1 `git commit`/fix)** | Edits code + tests and creates 1 atomic local commit per `N4`-verified fix *(never pushes)*. |
| `/handoff [blocker \| resolved]` | **Yes (in-place)** | Overwrites `## Current State` (and appends decisions/corrections) in `docs/{project}_handoff.md`. |
| `/aar [focus]` | **Mode 1: No · Mode 2: Yes** | Mode 1 launches 2nd window only (`0` writes); Mode 2 appends `Locked Decisions`/`Corrections`, `backlog.md`, specs, or staged rule diffs after approval. |

---

## 4. Reusable 4-Gate Scorecard: "Should I Build a Custom Skill?"

Whenever you wonder *"Should I make a skill for X?"*, run it through these **4 gates in order** (or paste the idea in chat and say **"run the 4-gate check on X"**):

1. **Gate 1 — Already Solved?** Check Section 5's inventory + `workflow-skill-creator` + `search_marketplace`. If a built-in command, installed plugin, or official Marketplace plugin covers 80%+ of it → **Don't build; use or install.**
2. **Gate 2 — Right Mechanism?** (Per `~/.gemini/antigravity/builtin/skills/agy-customizations/SKILL.md`):
   - Always-true constraint or guardrail ("never touch X", "always format Y") → **Rule** (`AGENTS.core.md` / `.agents/rules/*.md`), *not a skill*.
   - Deterministic file scan, parser, or format converter → **Script** (`scripts/*.py`), *not a skill*.
   - Pre/post tool lifecycle action → **Hook** (`hooks.json`), *not a skill*.
   - External API connection & auth → **MCP Server / Plugin**, *not a skill*.
   - **Multi-step procedure requiring LLM judgment + verification gates** → **Skill (`SKILL.md`)**.
3. **Gate 3 — Global vs. Project Scope?** Will you use it across **3+ projects and in Claude Code**? Put it in `agent-governance/skills/` (global). Only relevant to **one** repo (e.g., Artifax or Switchboard)? Put it in `<project>/.agents/skills/<name>/SKILL.md` (workspace-scoped) so global context stays lean.
4. **Gate 4 — Verifiable?** Can the skill end with an objective command/output check (**N4**) rather than self-graded prose?

### Vetted Gap Verdicts (`search_marketplace` + `backlog.md` Checked `2026-11-13`)

| Candidate Idea | Marketplace Match? | Gate Verdict | Recommended Action |
|:---|:---|:---|:---|
| **"Make what we just did a skill" helper** | Covered locally (`science` plugin) | **Skip Build (Already Installed)** | Use `workflow-skill-creator` (`~/.gemini/config/plugins/science/skills/workflow_skill_creator/SKILL.md`). Only copy to `agent-governance/skills/` if you ever disable `science` or want it in Claude Code. |
| **Google Workspace / Jira / Linear / Figma / Canva workflows** | **Yes** (`gdocs`, `gsheets`, `gslides`, `gmail`, `atlassian-twg-cli`, `linear`, `figma`, `canva`) | **Skip Build (Use Plugin)** | Install the official Marketplace plugin when needed instead of hand-rolling API skills. |
| **Skills Cheat Sheet Auto-Refresher** | None | **Build as Script (Not Skill)** | Deterministic YAML frontmatter scan → `scripts/sync_skills_router.py` (`N2`-safe `--check` / `--out`). Planned for [backlog.md](../backlog.md). |
| **Paged `.docx` Reader (`backlog.md` L76)** | `0` matches (`docx`/`office`) | **Build as Script (Not Skill)** | Deterministic `python-docx` → paged `.txt`/`.md` extractor in `~/.gemini/scripts/` so `read_file` never truncates long Word specs. |
| **1. Skill Eval & Head-to-Head Runner (`eval_skill`)** | `0` matches (`skill` evals) | **Build Global Skill #1** | High leverage ([backlog.md](../backlog.md#L126)): runs 3 structured prompt evals + rubric + pass/fail check before shipping/editing any skill in `agent-governance/skills/`. |
| **2. Legacy Project Onboarding Mode** | `0` matches | **Extend `/create_project` (Revise)** | 9 existing folders under `~/.gemini/projects/` lack `.git/` ([backlog.md](../backlog.md#L101)). Add an interactive audit-and-onboard mode to `/create_project` rather than creating a 10th skill. |
| **3. Asana / Smartsheet / Artifax / MS Office 365 Runbooks** | `0` matches (`asana`, `smartsheet`, `microsoft`) | **Build Workspace Skills (`.agents/skills/`)** | Because external writes carry **N11 / `50_external.md` X1–X6** risk (announce, dry-run, 1-object test), package repeatable API workflows inside each project's `.agents/skills/` folder (replacing the retired `~/.gemini/.agent/workflows/` copies noted in [backlog.md](../backlog.md#L121)). |

---

## 5. Full Disk-Verified `SKILL.md` Inventory (`74` Files)

> [!TIP]
> **Single Source of Truth:** Everything between `<!-- BEGIN AUTO-INVENTORY -->` and `<!-- END AUTO-INVENTORY -->` is generated directly from `SKILL.md` YAML frontmatter across `builtin/skills/`, `config/skills/`, and `config/plugins/*/skills/`. Re-running the scanner refreshes this block without touching Sections 1–4.

<!-- BEGIN AUTO-INVENTORY -->
**Disk Scan Summary (`2026-11-13`):** `74` total `SKILL.md` files — `14` Built-in (`11` mounted, `3` unmounted) · `9` Custom Global · `51` Installed Plugin (`6` `chrome-devtools-plugin`, `4` `mobbin`, `41` `science`).

### A. Built-in Skills (`14` files in `builtin/skills/`)

| Skill (`name`) | Status / Role | Summary (from `SKILL.md` frontmatter) | Source |
|:---|:---|:---|:---|
| `agy-customizations` | Mounted · Auto | Comprehensive guide and reference for the Antigravity Customization System. | `~/.gemini/antigravity/builtin/skills/agy-customizations/SKILL.md` |
| `antigravity-guide` | Mounted · Auto | Provides a comprehensive guide, quick reference, and sitemap for Google Antigravity (AGY), including the Antigravity CLI (agy), Antigr… | `~/.gemini/antigravity/builtin/skills/antigravity_guide/SKILL.md` |
| `automation` | Mounted · Auto + `/automation` | Interactive guide to design and create a scheduled background automation. | `~/.gemini/antigravity/builtin/skills/automation/SKILL.md` |
| `generative_ui` | Mounted · Auto | How to render rich interactive HTML widgets inline in the chat or as standalone artifacts. | `~/.gemini/antigravity/builtin/skills/generative_ui/SKILL.md` |
| `mcp-app-development` | Unmounted on disk | Build, package, and debug MCP Apps for Antigravity: MCP server tools whose results render as interactive UI in the conversation, in th… | `~/.gemini/antigravity/builtin/skills/mcp-app-development/SKILL.md` |
| `migrate-agent-settings` | Mounted · Auto | Migrates the user's MCP servers, skills, slash commands, subagents, and instruction files from other coding agents (Claude Code, Codex… | `~/.gemini/antigravity/builtin/skills/migrate-agent-settings/SKILL.md` |
| `migrate-workflows` | Mounted · Auto | Automatically migrate legacy workflows to modern skills across global and workspace configurations. | `~/.gemini/antigravity/builtin/skills/migrate-workflows/SKILL.md` |
| `swarm` | Mounted · Auto | (Preview & Quota Heavy) Run a swarm: several agents working in parallel on one task, each in its own conversation, collaborating throu… | `~/.gemini/antigravity/builtin/skills/native_swarm/SKILL.md` |
| `permissioned-github` | Unmounted on disk | Guidelines for interacting with GitHub and request permissions from the user when commands fail due to restrictions in the agent envir… | `~/.gemini/antigravity/builtin/skills/permissioned-github/SKILL.md` |
| `plugin` | Mounted · Auto + `/plugin` | How to manage and create plugins — namespaced bundles of skills, agents, rules, MCP servers and hooks that install, enable and disable… | `~/.gemini/antigravity/builtin/skills/plugin/SKILL.md` |
| `run-workflow` | Mounted · Auto | How to write and run a dynamic workflow script with the `run_workflow` tool: a Python script that orchestrates many agents with `agent… | `~/.gemini/antigravity/builtin/skills/run-workflow/SKILL.md` |
| `swarm_monitor` | Mounted · Worker-only (never call) | ONLY for the native-swarm worker whose brief says it is the monitor. | `~/.gemini/antigravity/builtin/skills/swarm_monitor/SKILL.md` |
| `swarm_narrator` | Mounted · Worker-only (never call) | ONLY for the native-swarm worker whose brief says it is the narrator. | `~/.gemini/antigravity/builtin/skills/swarm_narrator/SKILL.md` |
| `ui-plugin-navigation` | Mounted · Auto | Discover UI plugin panels relevant to the current task and surface a one-click pill in chat to open (toggle) them in the side pane. | `~/.gemini/antigravity/builtin/skills/ui-plugin-navigation/SKILL.md` |

### B. Custom Global Skills (`9` files in `config/skills/` ↔ `agent-governance/skills/`)

| Skill (`name`) | Invocation | Summary (from `SKILL.md` frontmatter) | Source |
|:---|:---|:---|:---|
| `aar` | `/aar` or Auto | Conducts an evidence-grounded After-Action Review (AAR) of an LLM/coding-agent session using MIT Lincoln Lab's AAE framework and Army… | `~/.gemini/config/skills/aar/SKILL.md` |
| `ambition_upgrade` | `/ambition_upgrade` or Auto | Upgrades a prompt, new idea, or mid-project feature/improvement along four kinds of ambition — altitude, depth, range, speed. | `~/.gemini/config/skills/ambition_upgrade/SKILL.md` |
| `audit_code` | `/audit_code` or Auto | Read-only audit of an existing codebase through one lens — general, crash, perf, structure, security, or all. | `~/.gemini/config/skills/audit_code/SKILL.md` |
| `create_project` | `/create_project` or Auto | Scaffolds a new project (or retrofits an existing folder) under `~/.gemini/projects/<project>/` with git init (N1), all 5 standard subfolders… | `~/.gemini/config/skills/create_project/SKILL.md` |
| `deepen_project` | `/deepen_project` or Auto | Makes a prompt or task deeper, not bigger. | `~/.gemini/config/skills/deepen_project/SKILL.md` |
| `eng_review` | `/eng_review` or Auto | Designs a new project or a mid-project feature/architectural upgrade before any code is written. | `~/.gemini/config/skills/eng_review/SKILL.md` |
| `fix_code` | `/fix_code` or Auto | Fixes problems one at a time, each proven by a test and committed on its own. | `~/.gemini/config/skills/fix_code/SKILL.md` |
| `handoff` | `/handoff` or Auto | Packages current project state, settled decisions, user corrections, and promoted session artifacts/mockups into `docs/{project}_handoff.md`… | `~/.gemini/config/skills/handoff/SKILL.md` |
| `steel_and_straw_men` | `/steel_and_straw_men` or Auto | Runs a three-pass sequential adversarial review on any proposal, plan, or decision — Steel-Man, Straw-Man, then Synthesis. | `~/.gemini/config/skills/steel_and_straw_men/SKILL.md` |

### C. Plugin Skills — Web & Design (`10` files across `chrome-devtools-plugin` & `mobbin`)

| Plugin | Skill (`name`) | Summary (from `SKILL.md` frontmatter) | Source |
|:---|:---|:---|:---|
| `chrome-devtools-plugin` | `a11y-debugging` | Uses Chrome DevTools MCP for accessibility (a11y) debugging and auditing based on web.dev guidelines. | `~/.gemini/config/plugins/chrome-devtools-plugin/skills/a11y-debugging/SKILL.md` |
| `chrome-devtools-plugin` | `chrome-devtools` | Uses Chrome DevTools via MCP for efficient debugging, troubleshooting and browser automation. | `~/.gemini/config/plugins/chrome-devtools-plugin/skills/chrome-devtools/SKILL.md` |
| `chrome-devtools-plugin` | `cookie-debugging` | Uses Chrome DevTools MCP for inspecting, debugging, and testing cookies, session state, authentication issues, and cookie consent comp… | `~/.gemini/config/plugins/chrome-devtools-plugin/skills/cookie-debugging/SKILL.md` |
| `chrome-devtools-plugin` | `debug-optimize-lcp` | Guides debugging and optimizing Largest Contentful Paint (LCP) using Chrome DevTools MCP tools. | `~/.gemini/config/plugins/chrome-devtools-plugin/skills/debug-optimize-lcp/SKILL.md` |
| `chrome-devtools-plugin` | `memory-leak-debugging` | Diagnoses and resolves memory leaks in JavaScript/Node.js applications. | `~/.gemini/config/plugins/chrome-devtools-plugin/skills/memory-leak-debugging/SKILL.md` |
| `chrome-devtools-plugin` | `troubleshooting` | Uses Chrome DevTools MCP and documentation to troubleshoot connection and target issues. | `~/.gemini/config/plugins/chrome-devtools-plugin/skills/troubleshooting/SKILL.md` |
| `mobbin` | `best-practices` | Tells your agent what Mobbin can and can't do and how the Mobbin skills work together, so it picks the right one or says when Mobbin i… | `~/.gemini/config/plugins/mobbin/skills/best-practices/SKILL.md` |
| `mobbin` | `plain-writing` | Makes every report a Mobbin skill writes read like a person wrote it, in plain interface terms. | `~/.gemini/config/plugins/mobbin/skills/plain-writing/SKILL.md` |
| `mobbin` | `redesign-screen` | Redesign any screen from patterns real apps ship. | `~/.gemini/config/plugins/mobbin/skills/redesign-screen/SKILL.md` |
| `mobbin` | `search` | Gets better results from every Mobbin search, so the references match what you're working on. | `~/.gemini/config/plugins/mobbin/skills/search/SKILL.md` |

### D. Plugin Skills — `science` Bundle (`41` files; includes 3 general utilities)

<details>
<summary>Expand all 41 <code>science</code> plugin skills (<code>workflow-skill-creator</code>, <code>credentials</code>, <code>uv</code>, plus 38 bio/literature skills)</summary>

| Plugin | Skill (`name`) | Summary (from `SKILL.md` frontmatter) | Source |
|:---|:---|:---|:---|
| `science` | `alphafold-database-fetch-and-analyze` | Retrieve and analyze AlphaFold predicted structures for a protein. | `~/.gemini/config/plugins/science/skills/alphafold_database_fetch_and_analyze/SKILL.md` |
| `science` | `alphagenome-atlas-website-links` | Constructs deep-links and URLs for the AlphaGenome Atlas website. | `~/.gemini/config/plugins/science/skills/alphagenome_atlas_website_links/SKILL.md` |
| `science` | `alphagenome-single-variant-analysis` | Analyzes genetic variant effects on gene expression (RNA-seq), chromatin accessibility (DNASE), histone marks (ChIP), and transcriptio… | `~/.gemini/config/plugins/science/skills/alphagenome_single_variant_analysis/SKILL.md` |
| `science` | `alphagenome-variant-impact-score` | Score, annotate, and analyze the functional impact of genetic variants using AlphaGenome Variant Impact (AVI) scores. | `~/.gemini/config/plugins/science/skills/alphagenome_variant_impact_score/SKILL.md` |
| `science` | `biomolecular-structure-viewer` | Interactive 3D biomolecular structure viewer via Mol*. | `~/.gemini/config/plugins/science/skills/biomolecular_structure_viewer/SKILL.md` |
| `science` | `chembl-database` | Query the ChEMBL database for bioactive molecules, drug targets, bioactivity data, approved drugs, and chemical structures. | `~/.gemini/config/plugins/science/skills/chembl_database/SKILL.md` |
| `science` | `clinical-trials-database` | Query ClinicalTrials.gov via APIv2. | `~/.gemini/config/plugins/science/skills/clinical_trials_database/SKILL.md` |
| `science` | `clinvar-database` | Use when needing clinical significance, pathogenicity classifications (e.g., Pathogenic, Benign, VUS), clinical evidence rationales, o… | `~/.gemini/config/plugins/science/skills/clinvar_database/SKILL.md` |
| `science` | `credentials` | Instructions for handling API keys and credentials safely, verifying their presence, and prompting the user to add them if missing usi… | `~/.gemini/config/plugins/science/skills/credentials/SKILL.md` |
| `science` | `dbsnp-database` | Use when you want to look up, map, and search for short genetic variants (SNPs, indels) in NCBI's dbSNP database. | `~/.gemini/config/plugins/science/skills/dbsnp_database/SKILL.md` |
| `science` | `embl-ebi-ols` | Query and search the EMBL-EBI Ontology Lookup Service (OLS) for biomedical ontology terms, definitions, and hierarchies across 250+ on… | `~/.gemini/config/plugins/science/skills/embl_ebi_ols/SKILL.md` |
| `science` | `encode-ccres-database` | Query the ENCODE Registry of cis-Regulatory Elements (cCREs) via the SCREEN GraphQL API, or make custom queries to the ENCODE Portal R… | `~/.gemini/config/plugins/science/skills/encode_ccres_database/SKILL.md` |
| `science` | `ensembl-database` | Query the Ensembl database to resolve gene, transcript, and protein IDs, fetch genomic or protein sequences, retrieve gene structures… | `~/.gemini/config/plugins/science/skills/ensembl_database/SKILL.md` |
| `science` | `foldseek-structural-search` | Performs 3D structural searches of proteins against various databases (PDB, AlphaFold, CATH, MGnify, etc.) using the Foldseek API. | `~/.gemini/config/plugins/science/skills/foldseek_structural_search/SKILL.md` |
| `science` | `gnomad-database` | Query the Genome Aggregation Database (gnomAD). | `~/.gemini/config/plugins/science/skills/gnomad_database/SKILL.md` |
| `science` | `gtex-database` | Use when you want to retrieve quantitative RNA expression data and variant eQTL information from the GTEx (Genotype-Tissue Expression)… | `~/.gemini/config/plugins/science/skills/gtex_database/SKILL.md` |
| `science` | `human-protein-atlas-database` | Use when you want to retrieve semi-quantitative protein expression and spatial localisation data from the Human Protein Atlas (HPA). | `~/.gemini/config/plugins/science/skills/human_protein_atlas_database/SKILL.md` |
| `science` | `interpro-database` | Identify domains, families, and sites in proteins; find all proteins in a family or sharing a domain; explore species distribution for… | `~/.gemini/config/plugins/science/skills/interpro_database/SKILL.md` |
| `science` | `jaspar-database` | Query the JASPAR database for Transcription Factor (TF) binding profiles. | `~/.gemini/config/plugins/science/skills/jaspar_database/SKILL.md` |
| `science` | `literature-search-arxiv` | Search for scientific papers, preprints, and publications on arXiv. | `~/.gemini/config/plugins/science/skills/literature_search_arxiv/SKILL.md` |
| `science` | `literature-search-biorxiv` | Browse, filter, and download life sciences, biology, and medical preprints from bioRxiv and medRxiv. | `~/.gemini/config/plugins/science/skills/literature_search_biorxiv/SKILL.md` |
| `science` | `literature-search-europepmc` | Search Europe PMC for scientific literature and download open-access full texts and PDFs. | `~/.gemini/config/plugins/science/skills/literature_search_europepmc/SKILL.md` |
| `science` | `literature-search-openalex` | Query the OpenAlex scholarly database for research papers, authors, institutions, topics, sources, publishers, funders, geo-locations,… | `~/.gemini/config/plugins/science/skills/literature_search_openalex/SKILL.md` |
| `science` | `ncbi-sequence-fetch` | Retrieve protein and nucleotide sequences from NCBI databases using E-utilities. | `~/.gemini/config/plugins/science/skills/ncbi_sequence_fetch/SKILL.md` |
| `science` | `openfda-database` | Query, search, and download data from the openFDA API for drugs, devices, foods, tobacco, cosmetics, animal and veterinary products, s… | `~/.gemini/config/plugins/science/skills/openfda_database/SKILL.md` |
| `science` | `opentargets-database` | Query Open Targets Platform for target-disease associations, drug target discovery, tractability/safety data, genetics/omics evidence,… | `~/.gemini/config/plugins/science/skills/opentargets_database/SKILL.md` |
| `science` | `pdb-database` | Use when you want to search for or download experimentally-determined 3D structures for biomolecules (proteins, nucleic acids, bound l… | `~/.gemini/config/plugins/science/skills/pdb_database/SKILL.md` |
| `science` | `predictingthepast` | Ancient text restoration, attribution, dating, contextualization, and embedding via Aeneas (Latin) / Ithaca (Ancient Greek). | `~/.gemini/config/plugins/science/skills/predictingthepast/SKILL.md` |
| `science` | `protein-sequence-msa` | Performs multiple sequence alignment of proteins with EBI Clustal Omega. | `~/.gemini/config/plugins/science/skills/protein_sequence_msa/SKILL.md` |
| `science` | `protein-sequence-similarity-search` | Searches for homologous protein sequences using MMseqs2 (fast, default) or BLAST (comprehensive, fallback). | `~/.gemini/config/plugins/science/skills/protein_sequence_similarity_search/SKILL.md` |
| `science` | `pubchem-database` | Query PubChem, search by name/CID/SMILES, retrieve properties, similarity/substructure searches, bioactivity, for cheminformatics. | `~/.gemini/config/plugins/science/skills/pubchem_database/SKILL.md` |
| `science` | `pubmed-database` | Search PubMed for scientific literature, including published clinical trials. | `~/.gemini/config/plugins/science/skills/pubmed_database/SKILL.md` |
| `science` | `pymol` | Visualize, analyze, and render protein and molecular structures using PyMOL. | `~/.gemini/config/plugins/science/skills/pymol/SKILL.md` |
| `science` | `quickgo-database` | Query the QuickGO and Evidence & Conclusion Ontology (ECO) REST API. | `~/.gemini/config/plugins/science/skills/quickgo_database/SKILL.md` |
| `science` | `reactome-database` | Query the Reactome database (Analysis and Content Services). | `~/.gemini/config/plugins/science/skills/reactome_database/SKILL.md` |
| `science` | `string-database` | Query the STRING database for protein-protein interactions (PPIs), functional enrichment, and homology. | `~/.gemini/config/plugins/science/skills/string_database/SKILL.md` |
| `science` | `ucsc-conservation-and-tfbs` | Fetch Evolutionary Conservation scores (phyloP, phastCons) and Transcription Factor Binding Sites (TFBS) from the UCSC Genome Browser. | `~/.gemini/config/plugins/science/skills/ucsc_conservation_and_tfbs/SKILL.md` |
| `science` | `unibind-database` | Queries the UniBind database for experimentally validated transcription factor (TF) binding sites. | `~/.gemini/config/plugins/science/skills/unibind_database/SKILL.md` |
| `science` | `uniprot-database` | Access protein metadata, function, taxonomy, and sequences across UniProtKB, UniParc, and UniRef. | `~/.gemini/config/plugins/science/skills/uniprot_database/SKILL.md` |
| `science` | `uv` | Checks whether the uv Python package manager is installed and installs it if missing. | `~/.gemini/config/plugins/science/skills/uv/SKILL.md` |
| `science` | `workflow-skill-creator` | Distills a completed user workflow or interaction into a reusable agent skill. | `~/.gemini/config/plugins/science/skills/workflow_skill_creator/SKILL.md` |

</details>
<!-- END AUTO-INVENTORY -->

---

## Revision history

| Version | Date | Tool | R## | Change |
|---|---|---|---|---|
| 01 | 2026-11-13 | antigravity | R5 | Created — workflow-routed Antigravity capabilities guide, custom-vs.-native overlap audit, 4-gate build scorecard, and 74-file disk-verified `AUTO-INVENTORY` block |
| 02 | 2026-11-13 | antigravity | R9 | Added "Which Skill & When" Mermaid decision flowchart, 5 end-to-end chaining tracks, prompt-chaining syntax & folder watchouts, custom CLI repo-write (`N1`) table, and `/goal` + `/schedule` governance pairings from prior chat `2bd3c699` |
| 03 | 2026-11-24 | antigravity | R11 | Updated `/kickoff_eng_review` → `/eng_review` (`New Project Mode` + `Mid-Project Mode`), added `Mid-Project Mode` routing for `/ambition_upgrade`, and refreshed Section 5B custom-skill inventory |
