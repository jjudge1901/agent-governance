---
project: governance
topic:   skills-router
type:    notes
status:  active
version: "11"
created: 2026-11-13
updated: 2026-12-18
tool:    antigravity
r_id:    R52
---

# Antigravity Skills & Capabilities Cheat Sheet

Use this router to pick the right capability in under 10 seconds and decide what is worth building as a custom skill. Keep it open beside chat (or open the interactive HTML explorer at [governance_skills-router_mockup.html](mockups/governance_skills-router_mockup.html)) and ask follow-up questions any time.

> [!IMPORTANT]
> **Testing your starting assumption ("there are lots of native skills I don't know about"):** Disk inspection found **98 `SKILL.md` files (`87` unique skill names)** plus **9 UI slash commands**, **but only 7 built-in skills are general user workflows**. The rest are your **12** custom skills (including `ui_design`, `/build_slice`, `/upgrade_project`, and `/ig_saved`), **70** domain plugin files (`59` unique plugin skills across `7` bundles, with `60` files / `49` unique across `5` split science plugins), **3** unmounted app skills, and **6** migration/swarm helpers you rarely or never call directly.

---

## 1. The 4 Layers People Call "Skills" (How Each Fires)

Antigravity separates **what you type (`/` menu)** from **what auto-loads (`SKILL.md` progressive disclosure)**. Confusing these layers is the #1 source of duplicate custom skills.

```mermaid
flowchart LR
    Prompt["Your Prompt or Goal"] --> Explicit{"Need hard UI gate or mode?"}
    Explicit -->|"Yes: type /command"| Slash["Layer 1: 9 UI Slash Commands"]
    Explicit -->|"No: describe task"| Auto["Progressive Disclosure Matcher"]
    Auto --> Custom["Layer 3: 12 Custom Skills (config/skills)"]
    Auto --> Builtin["Layer 2: 13 Mounted Built-in Skills"]
    Auto --> Plugins["Layer 4: 70 Plugin Files (7 bundles)"]
```

| Layer | Count on Disk | How It Activates | Portable to Claude Code? | Key Rule of Thumb |
|:---|:---|:---|:---|:---|
| **1. Native UI Slash Commands** | `9` platform modes (not `SKILL.md` files) | **Manual only** — you must type `/plan`, `/grill-me`, `/boost`, etc. The agent can recommend them, never execute them for you. | **No** (Antigravity UI only; Claude Code has its own plan mode) | Reach for these when you want a **UI behavior change** (Proceed gate, interview mode, long unattended loop, browser mode). |
| **2. Built-in Skills** (`~/.gemini/antigravity/builtin/skills`) | `16` total (`13` mounted, `3` unmounted) | **Auto-triggered** when your prompt matches `description` (`automation` and `plugin` also expose `/automation` and `/plugin`). | **No** (bundled inside Antigravity) | **7** are everyday workflows (`conversations` added); **3** (`swarm_monitor`, `swarm_narrator`, `swarm_pane`) are internal `/swarm` plumbing — **never invoke them manually**. |
| **3. Your Custom Global Skills** (`~/.gemini/config/skills`) | `12` canonical skills | **Both** — type `/<name>` explicitly **or** let the agent auto-load `SKILL.md` when your task matches (`build_slice`, `fix_code`, & `upgrade_project` are manual-only). | **Yes** — deployed 1:1 to `~/.claude/skills/` via [deploy_LLM_contract.py](../scripts/deploy_LLM_contract.py) | Put reusable, cross-tool engineering procedures here (`agent-governance/skills/` — including `ui_design`, `build_slice`, `upgrade_project`, and `ig_saved`). |
| **4. Installed Plugin Skills** (`~/.gemini/config/plugins`) | `70` files (`59` unique) across `7` skill plugins (+ `agent-governance` rules plugin) | **Auto-triggered** on matching domain prompts (`chrome-devtools-plugin` = `6`, `mobbin` = `4`, plus `5` split science bundles = `60` files / `49` unique). | **No** (unless migrated/copied) | The science plugins bundle **3 non-bio gems** you already own: `workflow-skill-creator`, `credentials`, and `uv`. |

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
    KER --> CP["/create_project [name]"] --> SlicePlan["/build_slice [T#] (1 ticket/chat + 2-axis review)"]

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
    UIBranch -->|"Interactive chart or widget"| GenUI["generative_ui + ui_design (or Mol* for 3D bio)"]
    UIBranch -->|"Web UI, landing page, or HTML mockup"| UIDes["ui_design (Taste + #56 CSS + browser check)"]

    SlicePlan --> Wrap{"Wrap-up, capture, or automate?"}
    Wrap -->|"Save chat workflow as skill"| WSC["workflow-skill-creator ('make this a skill')"]
    Wrap -->|"Archive, pin, or list chats"| ConvAPI["conversations (HTTP+JSON API)"]
    Wrap -->|"Recurring check or overnight loop"| AutoGoal["/automation (cron) or /goal (unattended N4 loop)"]
    Wrap -->|"Repeat bug, friction, or milestone"| AAR["/aar (2nd-window forensic review)"]
    Wrap -->|"Archive IG Saved folder"| IGS["/ig_saved (scroll + Whisper + stills)"]
    Wrap -->|"End session or switch tools"| Handoff["/handoff (updates _handoff.md Current State)"]
```

| Workflow Moment | Reach For First | Type It or Auto? | Origin | When to Escalate / Pair |
|:---|:---|:---|:---|:---|
| **Sharpen a rough prompt, new idea, or mid-project upgrade** | `/ambition_upgrade [grill]` | Type `/ambition_upgrade` | Custom | Runs `Cold / Kickoff`, `Mid-Project` (repo compound leverage), or `grill` mode (1-by-1 branch resolution) → pair with `/eng_review` or `/plan`. |
| **Resolve ambiguous design choices interactively** | `/grill-me` | Type `/grill-me` | Native Slash | Use for rapid 1-by-1 design alignment on *any* feature or doc. |
| **Architect & stress-test a new project or mid-project upgrade** | `/eng_review` | Type `/eng_review` | Custom | Runs `New Project` or `Mid-Project` mode with Facts vs. Decisions, Prototype-before-Spec, CIA Key Assumptions (`#05`), `steel_and_straw_men` subagent review, and `docs/<project>_tasks.md` slice generation. |
| **Execute one ticket from `docs/<project>_tasks.md`** | `/build_slice <T#\|A#\|next>` | Type `/build_slice` | Custom | Manual-only (`disable-model-invocation: true`); builds 1 vertical slice per focused chat with scope-creep capture, 2-axis fresh-context review (spec + quality), atomic commit, and auto-saved Locked Decisions. |
| **Initialize a brand-new empty project folder (`0 → 1`)** | `/create_project <name>` | Type `/create_project` | Custom | Calls `~/.gemini/scripts/validate_pass.py --init` to create `.git/`, 5 standard folders, `_spec.md`, `_handoff.md`, and `_tasks.md`, verifies `--check-project`, and offers `gh repo create`. |
| **Upgrade an existing legacy repo to Contract `v8.4.3`** | `/upgrade_project [path]` | Type `/upgrade_project` | Custom | Manual-only (`disable-model-invocation: true`, `0` startup tokens); runs `--check-project` + `--inventory`, reads all legacy docs, gets one batched approval plan, consolidates `_spec.md`/`_handoff.md`/`_tasks.md`, and proves zero loss via `--check-upgrade <baseline>`. |
| **Plan a multi-file(>20-line) code/doc change** | `/plan` | Type `/plan` | Native Slash | Generates a side-pane plan artifact with a **Proceed** approval gate before touching workspace code. |
| **Hard reasoning / architecture / gnarly bug** | `/boost` | Type `/boost` | Native Slash | Turns on deep multi-perspective thinking and stricter verification on complex engineering/research tasks. |
| **Adversarial critique of a specific proposal** | `/steel_and_straw_men` | Type or Auto | Custom | Runs strict 3-pass Steel-Man → Straw-Man (`#05` Key Assumptions Check) → Synthesis on any plan or decision. |
| **Read-only codebase health/bug/security audit** | `/audit_code [path] [lens]` | Type `/audit_code` | Custom | Produces ranked `file:line` findings (`general`, `crash`, `perf`, `structure` with Martin Fowler's 10 smells, `security`, `all`); pair `perf`/`crash`/`security` on web apps with `chrome-devtools-plugin` MCP (`LCP`, heap snapshots, cookies, `a11y`). |
| **Fix bugs 1-by-1 with tests & atomic commits** | `/fix_code <id\|bug\|all>` | Type `/fix_code` | Custom | Manual-only (`disable-model-invocation: true`); works off `/audit_code` output or a standalone bug description and commits each `N4`-verified fix separately. |
| **Web UI automation / authenticated sites** | `browser` subagent or `/browser` | Just ask (or `/browser`) | Native | Delegate directly ("go to X and…"); for DevTools perf/LCP/a11y/cookies/leaks, `chrome-devtools-plugin` (`6` skills) auto-loads. |
| **Redesign a UI screen from real app patterns** | `redesign-screen` + `search` | Just share screen/code | `mobbin` Plugin | Finds shipped app patterns on Mobbin and outputs before/after + plain-English rationale. |
| **Interactive chart, diagram, or visual explainer** | `generative_ui` + `ui_design` | Ask for interactive widget | Built-in + Custom | `generative_ui` governs iframe/embed mechanics while `ui_design` auto-loads alongside it for visual hierarchy, tabular numbers, and CSP-safe craft (use Mol* sidecar first for 3D biomolecules). |
| **Design or restyle web UI, landing page, or HTML mockup** | `ui_design` | Just ask (or `/ui_design`) | Custom | Auto-triggers on UI/mockup prompts: Mode 1 (`generative_ui` CSP/host-token/`<= 450px` embeds) vs. Mode 2 (standalone `OKLCH` palettes, `Taste` typography & anti-slop copy, `#56`'s 10 CSS rules, and `360px`/`1440px` `browser` checks). |
| **Fan out scripted work across 10+ files/modules** | `run-workflow` | Ask for a workflow | Built-in Skill | Writes a Python orchestration script (`agent`, `parallel`, `pipeline`, `phase`). Deterministic & cheaper than `swarm`. |
| **Parallel multi-agent collaboration + peer check** | `/teamwork` or `swarm` | Type `/teamwork` | Native / Built-in | **Preview & quota-heavy.** Spawns multiple agents sharing a message board. |
| **Long unattended run (e.g., overnight)** | `/goal` | Type `/goal` | Native Slash | Pair with `N4` command-checked loops (`trap-suite` runs or `/fix_code all`) so completion is proven objectively. |
| **Recurring cron task or one-shot timer** | `/schedule` or `/automation` | Type `/automation` | Native / Built-in | Pair with recurring drift checks (`python scripts/what_changed.py` or `python scripts/deploy_LLM_contract.py --check`). |
| **Context window getting long / sluggish** | `/compact` | Type `/compact` | Native Slash | Summarizes and compacts conversation history (remember `60_multi-agent.md` §6: re-read `_handoff.md` before next edit). |
| **Archive, pin, star, rename, list, or spawn local chats** | `conversations` | Just ask | Built-in Skill | Calls `ConversationService` (`archived: true` hides a thread while keeping `transcript.jsonl` intact; follow `X3` `GetConversation` first). |
| **End session, switch to Claude Code, or 3-strike stop** | `/handoff` | Type `/handoff` | Custom | Updates `docs/{project}_handoff.md` (`Current State`) via system clock and prints a copy-paste resume prompt. |
| **Post-mortem a recurring bug, friction, or milestone** | `/aar` (vs. `/learn`) | Type `/aar` | Custom | Opens a 2nd window via `agentapi`, scans `transcript.jsonl`, and routes fixes to `_handoff.md`, `*_tasks.md`, or contract rules. |
| **Extract, transcribe, or clean up Instagram Saved** | `/ig_saved [collection]` | Type `/ig_saved` | Custom | Runs two-pass scroll capture, `ffmpeg` + `faster-whisper` transcription, contact sheets, and `X1`–`X6` gated cleanup. |
| **Turn a workflow we just did in chat into a skill** | `workflow-skill-creator` | Say "make this a skill" | Science Plugins | Already installed! Distills a completed multi-step chat interaction into a reusable `SKILL.md`. |
| **Ask how Antigravity, CLI, rules, or plugins work** | `antigravity-guide` + `agy-customizations` | Just ask | Built-in Skills | Reads offline AGY 2.0/CLI/SDK subdocs and customization precedence rules (`skills/`, `rules/`, `plugins/`, `hooks.json`). |

### 2a. 5 End-to-End Chaining Tracks (Step 1 → Step 5)

| Track / Scenario | Step 1: Frame | Step 2: Design or Audit | Step 3: Scaffold or Plan | Step 4: Execute | Step 5: Close Out |
|:---|:---|:---|:---|:---|:---|
| **A. New Project *(fuzzy idea)*** | `/ambition_upgrade [grill]` *(Cold / Kickoff)* | `/eng_review` *(New Project + `*_tasks.md`)* | `/create_project <name>` | `/build_slice T1` *(1 ticket/chat + 2-axis review)* | `/handoff` *(+ `/aar` on milestone or friction)* |
| **B. New Project *(clear specs)*** | *(Skip upgrade)* | `/eng_review` *(New Project + `*_tasks.md`)* | `/create_project <name>` | `/build_slice T1` *(1 ticket/chat + 2-axis review)* | `/handoff` |
| **C. Feature / Doc in Existing Repo** | `/ambition_upgrade [grill]` *(Mid-Project, optional)* | `/eng_review` *(Mid-Project + `*_tasks.md`)* or `/grill-me` | `/plan` *(if 2+ files w/o board)* | `/build_slice <T#>` *(or direct + `/boost` if hard)* | `/handoff` |
| **D. Polishing / Buggy Existing Code** | *(Skip — start from code)* | `/audit_code [path] [lens \| all]` | *(Ranked report is the plan)* | `/fix_code <ID \| bug \| all>` *(test + 1 commit/fix)* | `/aar` *(if repeat bug)* → `/handoff` |
| **E. Standalone Architecture / Vendor Choice** | `/ambition_upgrade` *(optional)* | `/steel_and_straw_men` | Log choice in `_handoff.md` (`Locked Decisions`) | `/plan` → execute *(if code changes)* | `/handoff` |

> [!NOTE]
> **Ordering Rules (Never Double-Run):**
> - **`/eng_review` = Macro (architecture & blast radius)** — decides architecture, scope cuts, `What will not change`, and `First Slice` before code changes (`New Project Mode` once per new project; `Mid-Project Mode` for multi-component upgrades).
> - **`/plan` = Micro (once per multi-file slice)** — runs *after* `/eng_review` (and `/create_project` on new repos) on each slice (`2+` files or `~20+` lines). Never run `/plan` before `/eng_review`.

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

- **Slice-1 Execution Starter (`Step 2` after Pass 6 approval & `/create_project`):** When Slice 1 touches `2+` files or `~20+` lines, hand off directly into `/plan`:
  ```text
  /plan Implement Slice 1 from docs/<prefix>_spec.md
  ```
- **Parent-Repo Watchout (`Pass 6`):** `/eng_review` checks `~/.gemini/projects/<project>/`. If a sub-app (such as `Switchboard`) lives inside a differently named parent repo (such as `avtools`), open that parent workspace or state the repo folder name up front so Pass 6 finds `.git/` instead of scaffolding a duplicate folder.

---

## 3. Overlap & Collision Audit (Your 12 Custom Skills vs. Native)

Your custom toolkit has zero internal overlap — **all 12 custom skills complement native commands rather than duplicating them**, with **1 watch item**.

| Custom Skill(s) | Closest Native Capability | Verdict | How to Use Them Together |
|:---|:---|:---|:---|
| `ambition_upgrade` | *(No native equivalent)* | **Unique Upgrader (`deepen_project` Retired)** | Covers altitude, depth, range, and speed across `Cold / Kickoff Mode` and `Mid-Project Mode`; retired `deepen_project` in `R16` because `ambition_upgrade`'s Depth pass subsumed it. |
| `eng_review` | `/grill-me` + `/plan` | **Complementary Pipeline** | Use `eng_review` for macro architecture + CIA Key Assumptions Check (`#05`) + adversarial subagent review (`New Project Mode` before a repo exists → `/create_project`; `Mid-Project Mode` for multi-component upgrades with blast-radius & compatibility checks). Use `/grill-me` + `/plan` for slice-level alignment and execution gates. *(Minor Pass 1 overlap with `ambition_upgrade` noted in `backlog.md`.)* |
| `aar` | `/learn` | **Different Scope & Portability** | `/learn` is a quick Antigravity-only memory shortcut for a single tip. `/aar` is forensic, evidence-traced, and routes rules into `agent-governance` so **Claude Code and Codex inherit the lesson too**. Default to `/aar` for contract/workflow fixes. |
| `steel_and_straw_men` | `/boost` | **Complementary** | `/boost` upgrades the model's live reasoning budget during execution; `steel_and_straw_men` forces a structured 3-pass adversarial critique (`#05` Key Assumptions Check) on a proposal. |
| `build_slice` | `/plan` + `/goal` | **Guarded Vertical-Slice Executor** | Manual-only (`disable-model-invocation: true`) ticket runner off `docs/<project>_tasks.md`: 1 slice per chat, scope-creep capture to `A#`, 2-axis fresh-context review, atomic commit, and auto-saved Locked Decisions. |
| `audit_code` + `fix_code` | `chrome-devtools` (web pair) | **Unique High-Value Pair** | Lens-ranked read-only auditor (incl. Martin Fowler's 10 smells) + 1-commit-per-test-proven-fix loop (pair `perf`/`crash`/`a11y` with `chrome-devtools-plugin` MCP). `fix_code` carries `disable-model-invocation: true` (`R21`), so invoke it explicitly via `/fix_code`. |
| `create_project` + `upgrade_project` + `handoff` | *(No native equivalent)* | **Essential Contract Spine** | Splits `0 -> 1` new-repo scaffolding (`/create_project` via `--init`) from manual-only legacy repo upgrades (`/upgrade_project` via `--check-project`, `--inventory`, `--check-upgrade`) and unified `docs/<prefix>_handoff.md` checkpoints across Antigravity + Claude Code + Machine #2. |
| `ig_saved` | `browser` subagent + `/browser` | **Orchestrated Pipeline** | Wraps the built-in `browser` subagent in two-pass scroll capture, `yt-dlp`, `faster-whisper`, contact sheets, `N4` persistence gate, and `X1`–`X6` cleanup. |
| `ui_design` | `generative_ui` + `mobbin` | **Co-Triggered Visual Craft Partner** | `generative_ui` owns iframe container/CSP/embed mechanics; `ui_design` auto-loads alongside it (Mode 1) and drives standalone web apps & `docs/mockups/*.html` (Mode 2) with vetted `Taste` art direction, anti-slop copy, `OKLCH` restraint, `#56`'s 10 CSS rules, and `360px`/`1440px` `browser` checks. |

### 3a. Custom Toolkit CLI Signatures & Repo-Write Impact (`N1`)

Check the right-hand column before invoking a custom skill so you know whether `git status` must be clean (`N1`) and whether the skill commits or writes files:

| Command & Arguments | Writes to Repo? (`N1`) | What It Writes or Modifies |
|:---|:---|:---|
| `/ambition_upgrade <task>` | **No** (chat only) | Outputs upgraded prompt + skipped passes in chat; touches zero files. |
| `/steel_and_straw_men <proposal>` | **No** (chat only) | Outputs 3-pass Steel-Man → Straw-Man → Synthesis in chat; touches zero files. |
| `/eng_review <idea>` | **Spec/Plan doc only** | Writes `docs/<prefix>_spec.md` (`New Project Mode`) or `docs/<prefix>_<topic>_plan.md` (`Mid-Project Mode`) + `docs/<prefix>_tasks.md` (`T1..Tn`, incl. fold-into-spec cleanup) after Pass 6 approval; writes zero app code. |
| `/create_project <name> [goal]` | **Yes (+ initial commit)** | New/empty folders only (`0 -> 1`); runs `~/.gemini/scripts/validate_pass.py --init`, fills `docs/<prefix>_spec.md`, commits locally, and checks `--check-project --allow-no-remote`. |
| `/upgrade_project [path]` | **Yes (batched commits)** | Manual-only (`disable-model-invocation: true`); audits existing repo (`--check-project`, `--inventory`), consolidates legacy docs into `_spec.md`/`_handoff.md`/`_tasks.md` after batched approval, and proves parity + zero loss (`--check-upgrade`). |
| `/audit_code [path] [lens \| all]` | **Report only** | Read-only scan (`general`, `crash`, `perf`, `structure`, `security`, `all`); writes `docs/<project>_<lens>-audit_review.md`. |
| `/build_slice <T# \| A# \| next>` | **Yes (+ 1 `git commit`/slice)** | Executes 1 ticket from `docs/{project}_tasks.md`, runs 2-axis fresh-context review, updates `_tasks.md` + `_handoff.md`, and creates 1 local commit *(never pushes)*. |
| `/fix_code <ID \| bug \| all>` | **Yes (+ 1 `git commit`/fix)** | Edits code + tests and creates 1 atomic local commit per `N4`-verified fix *(never pushes)*. |
| `/handoff [blocker \| resolved]` | **Yes (in-place)** | Overwrites `## Current State` (and appends decisions/corrections) in `docs/{project}_handoff.md`. |
| `/ig_saved [collection \| cleanup <collection>]` | **Mode 1–3: `scratch/` only · Pass 4: Yes (`docs/` + commit) · Pass 5: External Instagram `X1`–`X6`** | Extracts to `scratch/` + `~/.gemini/documents/`; writes catalog to `docs/<project>_<topic>_notes.md` + optional gated Instagram cleanup. |
| `/aar [focus]` | **Mode 1: No · Mode 2: Yes** | Mode 1 launches 2nd window only (`0` writes); Mode 2 appends `Locked Decisions`/`Corrections`, `*_tasks.md` (`Parked Ideas`), specs, or staged rule diffs after approval. |
| `/ui_design [brief \| component \| mockup]` | **Mode 1: No (artifact dir) · Mode 2: Target UI/mockup files** | Auto-loads on UI/widget/mockup prompts; Mode 1 writes session HTML artifacts, Mode 2 writes/edits requested app UI or `docs/mockups/{prefix}_{topic}_mockup.html` (optional brief in `docs/<prefix>_design_notes.md`). |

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
5. **Gate 5 — Pre-Install Security & Work-PC Stdlib Gate (`N4` / `10_execution.md` §5):** Before copying any third-party skill into `skills/` or `~/.gemini/config/skills/`, stage it in `scratch/` and run `python scripts/validate_pass.py --vet-skill <path>` (checks stealth Unicode, prompt-injection overrides, `.env`/`.ssh` harvesting, `curl | sh` / webhook sinks, Python AST `eval`/`exec`/`shell=True`, and `trigger: always_on`). Keep all governance tooling on built-in Python stdlib (zero unapproved third-party CLIs on Machine #2's restricted work PC), and inspect `.env` presence only via quiet checks (`grep -sq "^VAR=" ~/.env` on Unix or `Select-String -Quiet "^VAR=" ~/.env` in PowerShell) — never `cat .env`, `printenv`, or raw key echoes.

### Vetted Gap Verdicts (`search_marketplace` + `backlog.md` Checked `2026-11-13`)

| Candidate Idea | Marketplace Match? | Gate Verdict | Recommended Action |
|:---|:---|:---|:---|
| **"Make what we just did a skill" helper** | Covered locally (split science plugins) | **Skip Build (Already Installed)** | Use `workflow-skill-creator` (`~/.gemini/config/plugins/chemistry/skills/workflow_skill_creator/SKILL.md`, bundled across the split science plugins). Only copy to `agent-governance/skills/` if you disable those plugins or want it in Claude Code. |
| **Google Workspace / Jira / Linear / Figma / Canva workflows** | **Yes** (`gdocs`, `gsheets`, `gslides`, `gmail`, `atlassian-twg-cli`, `linear`, `figma`, `canva`) | **Skip Build (Use Plugin)** | Install the official Marketplace plugin when needed instead of hand-rolling API skills. |
| **Skills Cheat Sheet Auto-Refresher** | None | **Build as Script (Not Skill)** | Deterministic YAML frontmatter scan → `scripts/sync_skills_router.py` (`N3`-safe `--check` / `--out`). Planned for [governance_tasks.md](governance_tasks.md) (`Parked Ideas`). |
| **Paged `.docx` Reader (`backlog.md` L76)** | `0` matches (`docx`/`office`) | **Build as Script (Not Skill)** | Deterministic `python-docx` → paged `.txt`/`.md` extractor in `~/.gemini/scripts/` so `read_file` never truncates long Word specs. |
| **1. Skill Eval & Head-to-Head Runner (`eval_skill`)** | `0` matches (`skill` evals) | **Build Global Skill #1** | High leverage ([governance_tasks.md](governance_tasks.md), `Parked Ideas`): runs 3 structured prompt evals + rubric + pass/fail check before shipping/editing any skill in `agent-governance/skills/`. |
| **2. Legacy Project Upgrade Mode** | `0` matches | **Shipped as `/upgrade_project` (`v8.4.3`)** | Split out of `/create_project` as a manual-only (`disable-model-invocation: true`, `0` startup tokens) skill powered by `~/.gemini/scripts/validate_pass.py` (`--check-project`, `--inventory`, `--check-upgrade`). |
| **3. Asana / Smartsheet / Artifax / MS Office 365 Runbooks** | `0` matches (`asana`, `smartsheet`, `microsoft`) | **Build Workspace Skills (`.agents/skills/`)** | Because external writes carry **N11 / `50_external.md` X1–X6** risk (announce, dry-run, 1-object test), package repeatable API workflows inside each project's `.agents/skills/` folder (replacing the retired `~/.gemini/.agent/workflows/` copies noted in [governance_tasks.md](governance_tasks.md), `Parked Ideas`). |

---

## 5. Full Disk-Verified `SKILL.md` Inventory (`98` Files; `87` Unique)

> [!TIP]
> **Single Source of Truth:** Everything between `<!-- BEGIN AUTO-INVENTORY -->` and `<!-- END AUTO-INVENTORY -->` is generated directly from `SKILL.md` YAML frontmatter across `builtin/skills/`, `config/skills/`, and `config/plugins/*/skills/`. Re-running the scanner refreshes this block without touching Sections 1–4.

<!-- BEGIN AUTO-INVENTORY -->
**Disk Scan Summary (`2026-12-18`):** `98` total `SKILL.md` files (`87` unique skill names) — `16` Built-in (`13` mounted, `3` unmounted) · `12` Custom Global · `70` Installed Plugin files (`6` `chrome-devtools-plugin`, `4` `mobbin`, `60` across `5` split science plugins = `49` unique science skills).

### A. Built-in Skills (`16` files in `builtin/skills/`)

| Skill (`name`) | Status / Role | Summary (from `SKILL.md` frontmatter) | Source |
|:---|:---|:---|:---|
| `agy-customizations` | Mounted · Auto | Comprehensive guide and reference for the Antigravity Customization System. Use to explain how customizations work, their… | `~/.gemini/antigravity/builtin/skills/agy-customizations/SKILL.md` |
| `antigravity-guide` | Mounted · Auto | Provides a comprehensive guide, quick reference, and sitemap for Google Antigravity (AGY), including the Antigravity CLI (agy),… | `~/.gemini/antigravity/builtin/skills/antigravity_guide/SKILL.md` |
| `automation` | Mounted · Auto + `/automation` | Interactive guide to design and create a scheduled background automation. Use this skill when the user wants to create an… | `~/.gemini/antigravity/builtin/skills/automation/SKILL.md` |
| `conversations` | Mounted · Auto | Manage local Antigravity conversations programmatically over HTTP+JSON: create a new conversation (with an optional initial… | `~/.gemini/antigravity/builtin/skills/conversations/SKILL.md` |
| `generative_ui` | Mounted · Auto | How to render rich interactive HTML widgets inline in the chat or as standalone artifacts. Use this skill when you want to show… | `~/.gemini/antigravity/builtin/skills/generative_ui/SKILL.md` |
| `mcp-app-development` | Mounted · Auto | Build, package, and debug MCP Apps for Antigravity: MCP server tools whose results render as interactive UI in the conversation,… | `~/.gemini/antigravity/builtin/skills/mcp-app-development/SKILL.md` |
| `migrate-agent-settings` | Mounted · Auto | Migrates the user's MCP servers, skills, slash commands, subagents, and instruction files from other coding agents (Claude Code,… | `~/.gemini/antigravity/builtin/skills/migrate-agent-settings/SKILL.md` |
| `migrate-workflows` | Mounted · Auto | Automatically migrate legacy workflows to modern skills across global and workspace configurations. Scans for existing… | `~/.gemini/antigravity/builtin/skills/migrate-workflows/SKILL.md` |
| `swarm` | Unmounted on disk (now `swarm` tool) | (Preview & Quota Heavy) Run a swarm: several agents working in parallel on one task, each in its own conversation, collaborating… | `~/.gemini/antigravity/builtin/skills/native_swarm/SKILL.md` |
| `permissioned-github` | Unmounted on disk | Guidelines for interacting with GitHub and request permissions from the user when commands fail due to restrictions in the agent… | `~/.gemini/antigravity/builtin/skills/permissioned-github/SKILL.md` |
| `plugin` | Mounted · Auto + `/plugin` | How to manage and create plugins — namespaced bundles of skills, agents, rules, MCP servers and hooks that install, enable and… | `~/.gemini/antigravity/builtin/skills/plugin/SKILL.md` |
| `run-workflow` | Mounted · Auto | How to write and run a dynamic workflow script with the `run_workflow` tool: a Python script that orchestrates many agents with… | `~/.gemini/antigravity/builtin/skills/run-workflow/SKILL.md` |
| `swarm_monitor` | Mounted · Worker-only (never call) | ONLY for the native-swarm worker whose brief says it is the monitor. On a timer, it checks whether the whole swarm has stalled… | `~/.gemini/antigravity/builtin/skills/swarm_monitor/SKILL.md` |
| `swarm_narrator` | Unmounted on disk | ONLY for the native-swarm worker whose brief says it is the narrator. It watches the board and keeps the facts behind the user's… | `~/.gemini/antigravity/builtin/skills/swarm_narrator/SKILL.md` |
| `swarm_pane` | Mounted · Coordinator-only (active `/swarm`) | ONLY for the coordinator of an active /swarm session. What the coordinator writes so the Swarm UI's Overview can show the… | `~/.gemini/antigravity/builtin/skills/swarm_pane/SKILL.md` |
| `ui-plugin-navigation` | Mounted · Auto | Discover UI plugin panels relevant to the current task and surface a one-click pill in chat to open (toggle) them in the side… | `~/.gemini/antigravity/builtin/skills/ui-plugin-navigation/SKILL.md` |

### B. Custom Global Skills (`12` files in `config/skills/` ↔ `agent-governance/skills/`)

| Skill (`name`) | Invocation | Summary (from `SKILL.md` frontmatter) | Source |
|:---|:---|:---|:---|
| `aar` | `/aar` or Auto | Runs an evidence-grounded After-Action Review (AAR) in a second chat window via agentapi, routing findings to… | `~/.gemini/config/skills/aar/SKILL.md` |
| `ambition_upgrade` | `/ambition_upgrade` or Auto | Upgrades a prompt, new idea, or mid-project feature/improvement along four kinds of ambition — altitude, depth, range, speed (with optional `grill` mode)… | `~/.gemini/config/skills/ambition_upgrade/SKILL.md` |
| `audit_code` | `/audit_code` or Auto | Read-only audit of an existing codebase through one lens — general, crash, perf, structure (incl. Fowler 10 smells), security, or all… | `~/.gemini/config/skills/audit_code/SKILL.md` |
| `build_slice` | `/build_slice` *(manual only)* | Executes one vertical slice ticket (`T#` or `A#`) from `docs/{project}_tasks.md` in a single focused run with 2-axis fresh-context review and atomic commit… | `~/.gemini/config/skills/build_slice/SKILL.md` |
| `create_project` | `/create_project` or Auto | Scaffolds a brand-new empty project at ~/.gemini/projects/<project>/ using ~/.gemini/scripts/validate_pass.py --init… | `~/.gemini/config/skills/create_project/SKILL.md` |
| `eng_review` | `/eng_review` or Auto | Designs a new project or a mid-project feature/architectural upgrade before any code is written. Clarifies context, challenges… | `~/.gemini/config/skills/eng_review/SKILL.md` |
| `fix_code` | `/fix_code` *(manual only)* | Fixes problems one at a time, each proven by a test and committed on its own. Takes an audit finding ID, a bug description, or… | `~/.gemini/config/skills/fix_code/SKILL.md` |
| `handoff` | `/handoff` or Auto | Packages current project state, settled decisions, user corrections, and promoted session artifacts/mockups into… | `~/.gemini/config/skills/handoff/SKILL.md` |
| `ig_saved` | `/ig_saved` or Auto | Extracts, downloads, transcribes, and catalogs Instagram Saved collections using incremental browser scroll-accumulation,… | `~/.gemini/config/skills/ig_saved/SKILL.md` |
| `steel_and_straw_men` | `/steel_and_straw_men` or Auto | Runs a three-pass sequential adversarial review on any proposal, plan, or decision — Steel-Man, Straw-Man, then Synthesis. Use… | `~/.gemini/config/skills/steel_and_straw_men/SKILL.md` |
| `ui_design` | `/ui_design` or Auto *(co-triggers with `generative_ui`)* | Always read alongside `generative_ui` when designing, building, or styling web UI, HTML mockups, dashboards, charts, landing pages, CSS, or interactive widgets… | `~/.gemini/config/skills/ui_design/SKILL.md` |
| `upgrade_project` | `/upgrade_project` *(manual only)* | Upgrades any existing pre-v8.4 or legacy repository to full Contract v8.4.3 parity using ~/.gemini/scripts/validate_pass.py (--check-project, --inventory, --check-upgrade)… | `~/.gemini/config/skills/upgrade_project/SKILL.md` |

### C. Plugin Skills — Web & Design (`10` files across `chrome-devtools-plugin` & `mobbin`)

| Plugin | Skill (`name`) | Summary (from `SKILL.md` frontmatter) | Source |
|:---|:---|:---|:---|
| `chrome-devtools-plugin` | `a11y-debugging` | Uses Chrome DevTools MCP for accessibility (a11y) debugging and auditing based on web.dev guidelines. Use when testing semantic… | `~/.gemini/config/plugins/chrome-devtools-plugin/skills/a11y-debugging/SKILL.md` |
| `chrome-devtools-plugin` | `chrome-devtools` | Uses Chrome DevTools via MCP for efficient debugging, troubleshooting and browser automation. Use when debugging web pages,… | `~/.gemini/config/plugins/chrome-devtools-plugin/skills/chrome-devtools/SKILL.md` |
| `chrome-devtools-plugin` | `cookie-debugging` | Uses Chrome DevTools MCP for inspecting, debugging, and testing cookies, session state, authentication issues, and cookie… | `~/.gemini/config/plugins/chrome-devtools-plugin/skills/cookie-debugging/SKILL.md` |
| `chrome-devtools-plugin` | `debug-optimize-lcp` | Guides debugging and optimizing Largest Contentful Paint (LCP) using Chrome DevTools MCP tools. Use this skill whenever the user… | `~/.gemini/config/plugins/chrome-devtools-plugin/skills/debug-optimize-lcp/SKILL.md` |
| `chrome-devtools-plugin` | `memory-leak-debugging` | Diagnoses and resolves memory leaks in JavaScript/Node.js applications. Use when a user reports high memory usage, OOM errors,… | `~/.gemini/config/plugins/chrome-devtools-plugin/skills/memory-leak-debugging/SKILL.md` |
| `chrome-devtools-plugin` | `troubleshooting` | Uses Chrome DevTools MCP and documentation to troubleshoot connection and target issues. Trigger this skill when list_pages,… | `~/.gemini/config/plugins/chrome-devtools-plugin/skills/troubleshooting/SKILL.md` |
| `mobbin` | `best-practices` | Tells your agent what Mobbin can and can't do and how the Mobbin skills work together, so it picks the right one or says when… | `~/.gemini/config/plugins/mobbin/skills/best-practices/SKILL.md` |
| `mobbin` | `plain-writing` | Makes every report a Mobbin skill writes read like a person wrote it, in plain interface terms. Use only when a Mobbin skill… | `~/.gemini/config/plugins/mobbin/skills/plain-writing/SKILL.md` |
| `mobbin` | `redesign-screen` | Redesign any screen from patterns real apps ship. Share a screenshot, your code or a design file, and the skill finds how apps… | `~/.gemini/config/plugins/mobbin/skills/redesign-screen/SKILL.md` |
| `mobbin` | `search` | Gets better results from every Mobbin search, so the references match what you're working on. Use before every call to… | `~/.gemini/config/plugins/mobbin/skills/search/SKILL.md` |

### D. Plugin Skills — Split Science Bundles (`60` files across `5` plugins; `49` unique skills)

<details>
<summary>Expand all 60 science plugin files across <code>chemistry</code> (14), <code>genomics</code> (18), <code>science-overview</code> (1), <code>scientific-literature</code> (11), and <code>structural-biology</code> (16)</summary>

| Plugin | Skill (`name`) | Summary (from `SKILL.md` frontmatter) | Source |
|:---|:---|:---|:---|
| `chemistry` | `chembl-database` | Query the ChEMBL database for bioactive molecules, drug targets, bioactivity data, approved drugs, and chemical structures. Use… | `~/.gemini/config/plugins/chemistry/skills/chembl_database/SKILL.md` |
| `chemistry` | `cheminformatics-cofolding` | Co-folds protein-ligand, protein-DNA/RNA, and covalent inhibitor complexes: prepares AlphaFold 3 JSON, Boltz-2 YAML, and Boltz… | `~/.gemini/config/plugins/chemistry/skills/cheminformatics_cofolding/SKILL.md` |
| `chemistry` | `cheminformatics-core` | Computes RDKit physicochemical descriptors (MW, cLogP, TPSA, CNS MPO, SA score), PAINS/Brenk structural alerts, pH 7.4… | `~/.gemini/config/plugins/chemistry/skills/cheminformatics_core/SKILL.md` |
| `chemistry` | `cheminformatics-doc2mol` | Extracts and curates validated chemical structures from patents, literature, synthesis procedures, and Markush core/R-group… | `~/.gemini/config/plugins/chemistry/skills/cheminformatics_doc2mol/SKILL.md` |
| `chemistry` | `cheminformatics-ml` | Trains, benchmarks, and evaluates predictive SAR and QSAR/ADMET models for chemical series: small-N regularized regressors,… | `~/.gemini/config/plugins/chemistry/skills/cheminformatics_ml/SKILL.md` |
| `chemistry` | `cheminformatics-physics` | Simulates 3D molecular physics, conformer ensembles, and CADD workflows: pH-dependent ligand and receptor protonation, ETKDGv3… | `~/.gemini/config/plugins/chemistry/skills/cheminformatics_physics/SKILL.md` |
| `chemistry` | `cheminformatics-reactions` | Proposes and models organic reactions, retrosynthesis, multi-step synthesis routes, intramolecular cyclizations, and reaction… | `~/.gemini/config/plugins/chemistry/skills/cheminformatics_reactions/SKILL.md` |
| `chemistry` | `credentials` | Instructions for handling API keys and credentials safely, verifying their presence, and prompting the user to add them if… | `~/.gemini/config/plugins/chemistry/skills/credentials/SKILL.md` |
| `chemistry` | `literature-search-openalex` | Query the OpenAlex scholarly database for research papers, authors, institutions, topics, sources, publishers, funders,… | `~/.gemini/config/plugins/chemistry/skills/literature_search_openalex/SKILL.md` |
| `chemistry` | `pubchem-database` | Query PubChem, search by name/CID/SMILES, retrieve properties, similarity/substructure searches, bioactivity, for… | `~/.gemini/config/plugins/chemistry/skills/pubchem_database/SKILL.md` |
| `chemistry` | `pubmed-database` | Search PubMed for scientific literature, including published clinical trials. Fetch abstracts and full text. Link published… | `~/.gemini/config/plugins/chemistry/skills/pubmed_database/SKILL.md` |
| `chemistry` | `rdkit-general` | Generates 2D chemical structure depictions (PNG/SVG), interactive HTML compound grids, standalone chemical… | `~/.gemini/config/plugins/chemistry/skills/rdkit_general/SKILL.md` |
| `chemistry` | `uv` | Checks whether the uv Python package manager is installed and installs it if missing. Ensures uv is on PATH. Use when another… | `~/.gemini/config/plugins/chemistry/skills/uv/SKILL.md` |
| `chemistry` | `workflow-skill-creator` | Distills a completed user workflow or interaction into a reusable agent skill. Use when the user asks to turn their workflow,… | `~/.gemini/config/plugins/chemistry/skills/workflow_skill_creator/SKILL.md` |
| `genomics` | `alphagenome-atlas-website-links` | Constructs deep-links and URLs for the AlphaGenome Atlas website. Supports generating single-variant exploration links (1-based… | `~/.gemini/config/plugins/genomics/skills/alphagenome_atlas_website_links/SKILL.md` |
| `genomics` | `alphagenome-single-variant-analysis` | Analyzes genetic variant effects on gene expression (RNA-seq), chromatin accessibility (DNASE), histone marks (ChIP), and… | `~/.gemini/config/plugins/genomics/skills/alphagenome_single_variant_analysis/SKILL.md` |
| `genomics` | `alphagenome-variant-impact-score` | Score, annotate, and analyze the functional impact of genetic variants using AlphaGenome Variant Impact (AVI) scores. Query… | `~/.gemini/config/plugins/genomics/skills/alphagenome_variant_impact_score/SKILL.md` |
| `genomics` | `clinvar-database` | Use when needing clinical significance, pathogenicity classifications (e.g., Pathogenic, Benign, VUS), clinical evidence… | `~/.gemini/config/plugins/genomics/skills/clinvar_database/SKILL.md` |
| `genomics` | `credentials` | Instructions for handling API keys and credentials safely, verifying their presence, and prompting the user to add them if… | `~/.gemini/config/plugins/genomics/skills/credentials/SKILL.md` |
| `genomics` | `dbsnp-database` | Use when you want to look up, map, and search for short genetic variants (SNPs, indels) in NCBI's dbSNP database. Resolves… | `~/.gemini/config/plugins/genomics/skills/dbsnp_database/SKILL.md` |
| `genomics` | `embl-ebi-ols` | Query and search the EMBL-EBI Ontology Lookup Service (OLS) for biomedical ontology terms, definitions, and hierarchies across… | `~/.gemini/config/plugins/genomics/skills/embl_ebi_ols/SKILL.md` |
| `genomics` | `encode-ccres-database` | Query the ENCODE Registry of cis-Regulatory Elements (cCREs) via the SCREEN GraphQL API, or make custom queries to the ENCODE… | `~/.gemini/config/plugins/genomics/skills/encode_ccres_database/SKILL.md` |
| `genomics` | `ensembl-database` | Query the Ensembl database to resolve gene, transcript, and protein IDs, fetch genomic or protein sequences, retrieve gene… | `~/.gemini/config/plugins/genomics/skills/ensembl_database/SKILL.md` |
| `genomics` | `gnomad-database` | Query the Genome Aggregation Database (gnomAD). Use when determining the rarity or allele frequency of specific genetic… | `~/.gemini/config/plugins/genomics/skills/gnomad_database/SKILL.md` |
| `genomics` | `gtex-database` | Use when you want to retrieve quantitative RNA expression data and variant eQTL information from the GTEx (Genotype-Tissue… | `~/.gemini/config/plugins/genomics/skills/gtex_database/SKILL.md` |
| `genomics` | `jaspar-database` | Query the JASPAR database for Transcription Factor (TF) binding profiles. Use when retrieving Position Frequency Matrices (PFMs)… | `~/.gemini/config/plugins/genomics/skills/jaspar_database/SKILL.md` |
| `genomics` | `opentargets-database` | Query Open Targets Platform for target-disease associations, drug target discovery, tractability/safety data, genetics/omics… | `~/.gemini/config/plugins/genomics/skills/opentargets_database/SKILL.md` |
| `genomics` | `quickgo-database` | Query the QuickGO and Evidence & Conclusion Ontology (ECO) REST API. Use this when you need to map genes to biological… | `~/.gemini/config/plugins/genomics/skills/quickgo_database/SKILL.md` |
| `genomics` | `ucsc-conservation-and-tfbs` | Fetch Evolutionary Conservation scores (phyloP, phastCons) and Transcription Factor Binding Sites (TFBS) from the UCSC Genome… | `~/.gemini/config/plugins/genomics/skills/ucsc_conservation_and_tfbs/SKILL.md` |
| `genomics` | `unibind-database` | Queries the UniBind database for experimentally validated transcription factor (TF) binding sites. Use when retrieving direct… | `~/.gemini/config/plugins/genomics/skills/unibind_database/SKILL.md` |
| `genomics` | `uv` | Checks whether the uv Python package manager is installed and installs it if missing. Ensures uv is on PATH. Use when another… | `~/.gemini/config/plugins/genomics/skills/uv/SKILL.md` |
| `genomics` | `workflow-skill-creator` | Distills a completed user workflow or interaction into a reusable agent skill. Use when the user asks to turn their workflow,… | `~/.gemini/config/plugins/genomics/skills/workflow_skill_creator/SKILL.md` |
| `science-overview` | `science-overview` | Antigravity for science highlights and an overview of the main science plugins. Use when the user asks what's new in Antigravity… | `~/.gemini/config/plugins/science-overview/skills/science_overview/SKILL.md` |
| `scientific-literature` | `clinical-trials-database` | Query ClinicalTrials.gov via APIv2. Use when you want to search for trials by condition, drug, location, status, or phase;… | `~/.gemini/config/plugins/scientific-literature/skills/clinical_trials_database/SKILL.md` |
| `scientific-literature` | `credentials` | Instructions for handling API keys and credentials safely, verifying their presence, and prompting the user to add them if… | `~/.gemini/config/plugins/scientific-literature/skills/credentials/SKILL.md` |
| `scientific-literature` | `literature-search-arxiv` | Search for scientific papers, preprints, and publications on arXiv. Extract metadata, abstracts, and download full-text PDFs or… | `~/.gemini/config/plugins/scientific-literature/skills/literature_search_arxiv/SKILL.md` |
| `scientific-literature` | `literature-search-biorxiv` | Browse, filter, and download life sciences, biology, and medical preprints from bioRxiv and medRxiv. Supports fetching paper… | `~/.gemini/config/plugins/scientific-literature/skills/literature_search_biorxiv/SKILL.md` |
| `scientific-literature` | `literature-search-europepmc` | Search Europe PMC for scientific literature and download open-access full texts and PDFs. Retrieve full-text XML/plain text by… | `~/.gemini/config/plugins/scientific-literature/skills/literature_search_europepmc/SKILL.md` |
| `scientific-literature` | `literature-search-openalex` | Query the OpenAlex scholarly database for research papers, authors, institutions, topics, sources, publishers, funders,… | `~/.gemini/config/plugins/scientific-literature/skills/literature_search_openalex/SKILL.md` |
| `scientific-literature` | `openfda-database` | Query, search, and download data from the openFDA API for drugs, devices, foods, tobacco, cosmetics, animal and veterinary… | `~/.gemini/config/plugins/scientific-literature/skills/openfda_database/SKILL.md` |
| `scientific-literature` | `predictingthepast` | Ancient text restoration, attribution, dating, contextualization, and embedding via Aeneas (Latin) / Ithaca (Ancient Greek). Use… | `~/.gemini/config/plugins/scientific-literature/skills/predictingthepast/SKILL.md` |
| `scientific-literature` | `pubmed-database` | Search PubMed for scientific literature, including published clinical trials. Fetch abstracts and full text. Link published… | `~/.gemini/config/plugins/scientific-literature/skills/pubmed_database/SKILL.md` |
| `scientific-literature` | `uv` | Checks whether the uv Python package manager is installed and installs it if missing. Ensures uv is on PATH. Use when another… | `~/.gemini/config/plugins/scientific-literature/skills/uv/SKILL.md` |
| `scientific-literature` | `workflow-skill-creator` | Distills a completed user workflow or interaction into a reusable agent skill. Use when the user asks to turn their workflow,… | `~/.gemini/config/plugins/scientific-literature/skills/workflow_skill_creator/SKILL.md` |
| `structural-biology` | `alphafold-database-fetch-and-analyze` | Retrieve and analyze AlphaFold predicted structures for a protein. Use when the user provides a specific UniProt Accession ID… | `~/.gemini/config/plugins/structural-biology/skills/alphafold_database_fetch_and_analyze/SKILL.md` |
| `structural-biology` | `biomolecular-structure-viewer` | Interactive 3D biomolecular structure viewer via Mol*. Renders 3D molecular structures from local workspace files (.cif, .mmcif,… | `~/.gemini/config/plugins/structural-biology/skills/biomolecular_structure_viewer/SKILL.md` |
| `structural-biology` | `credentials` | Instructions for handling API keys and credentials safely, verifying their presence, and prompting the user to add them if… | `~/.gemini/config/plugins/structural-biology/skills/credentials/SKILL.md` |
| `structural-biology` | `foldseek-structural-search` | Performs 3D structural searches of proteins against various databases (PDB, AlphaFold, CATH, MGnify, etc.) using the Foldseek… | `~/.gemini/config/plugins/structural-biology/skills/foldseek_structural_search/SKILL.md` |
| `structural-biology` | `human-protein-atlas-database` | Use when you want to retrieve semi-quantitative protein expression and spatial localisation data from the Human Protein Atlas… | `~/.gemini/config/plugins/structural-biology/skills/human_protein_atlas_database/SKILL.md` |
| `structural-biology` | `interpro-database` | Identify domains, families, and sites in proteins; find all proteins in a family or sharing a domain; explore species… | `~/.gemini/config/plugins/structural-biology/skills/interpro_database/SKILL.md` |
| `structural-biology` | `ncbi-sequence-fetch` | Retrieve protein and nucleotide sequences from NCBI databases using E-utilities. Supports direct accession lookup, CDS… | `~/.gemini/config/plugins/structural-biology/skills/ncbi_sequence_fetch/SKILL.md` |
| `structural-biology` | `pdb-database` | Use when you want to search for or download experimentally-determined 3D structures for biomolecules (proteins, nucleic acids,… | `~/.gemini/config/plugins/structural-biology/skills/pdb_database/SKILL.md` |
| `structural-biology` | `protein-sequence-msa` | Performs multiple sequence alignment of proteins with EBI Clustal Omega. Use when you need to align multiple sequences to assess… | `~/.gemini/config/plugins/structural-biology/skills/protein_sequence_msa/SKILL.md` |
| `structural-biology` | `protein-sequence-similarity-search` | Searches for homologous protein sequences using MMseqs2 (fast, default) or BLAST (comprehensive, fallback). Trigger this… | `~/.gemini/config/plugins/structural-biology/skills/protein_sequence_similarity_search/SKILL.md` |
| `structural-biology` | `pymol` | Visualize, analyze, and render protein and molecular structures using PyMOL. Use when the user wants to create images of protein… | `~/.gemini/config/plugins/structural-biology/skills/pymol/SKILL.md` |
| `structural-biology` | `reactome-database` | Query the Reactome database (Analysis and Content Services). Use when the user asks about pathway analysis, gene list… | `~/.gemini/config/plugins/structural-biology/skills/reactome_database/SKILL.md` |
| `structural-biology` | `string-database` | Query the STRING database for protein-protein interactions (PPIs), functional enrichment, and homology. Use when the user asks… | `~/.gemini/config/plugins/structural-biology/skills/string_database/SKILL.md` |
| `structural-biology` | `uniprot-database` | Access protein metadata, function, taxonomy, and sequences across UniProtKB, UniParc, and UniRef. Use when searching for… | `~/.gemini/config/plugins/structural-biology/skills/uniprot_database/SKILL.md` |
| `structural-biology` | `uv` | Checks whether the uv Python package manager is installed and installs it if missing. Ensures uv is on PATH. Use when another… | `~/.gemini/config/plugins/structural-biology/skills/uv/SKILL.md` |
| `structural-biology` | `workflow-skill-creator` | Distills a completed user workflow or interaction into a reusable agent skill. Use when the user asks to turn their workflow,… | `~/.gemini/config/plugins/structural-biology/skills/workflow_skill_creator/SKILL.md` |

</details>
<!-- END AUTO-INVENTORY -->

---

## Revision history

| Version | Date | Tool | R## | Change |
|---|---|---|---|---|
| 01 | 2026-11-13 | antigravity | R5 | Created — workflow-routed Antigravity capabilities guide, custom-vs.-native overlap audit, 4-gate build scorecard, and 74-file disk-verified `AUTO-INVENTORY` block |
| 02 | 2026-11-13 | antigravity | R9 | Added "Which Skill & When" Mermaid decision flowchart, 5 end-to-end chaining tracks, prompt-chaining syntax & folder watchouts, custom CLI repo-write (`N1`) table, and `/goal` + `/schedule` governance pairings from prior chat `2bd3c699` |
| 03 | 2026-11-24 | antigravity | R11 | Updated `/kickoff_eng_review` → `/eng_review` (`New Project Mode` + `Mid-Project Mode`), added `Mid-Project Mode` routing for `/ambition_upgrade`, and refreshed Section 5B custom-skill inventory |
| 04 | 2026-11-27 | antigravity | R16 | Retired `deepen_project` (subsumed by `ambition_upgrade`'s Depth pass); updated custom skill counts (`9` → `8`, `74` → `73` total) across Sections 1, 2a, 3, 3a, and 5B |
| 05 | 2026-11-30 | antigravity | R30 | Added `/ig_saved` across Sections 1, 2, 3, 3a, and 5B (`8` → `9` custom skills) and refreshed `AUTO-INVENTORY` (`95` `SKILL.md` files, `84` unique) for `16` built-in skills and the `5` split science plugins |
| 06 | 2026-11-30 | antigravity | R16 | Linked companion interactive explorer `docs/mockups/governance_skills-router_mockup.html`, added `conversations` router row, folded `2bd3c699` `chrome-devtools` + `/audit_code perf` pairing & Slice-1 `/plan` starter, noted `#05` Key Assumptions & `disable-model-invocation: true` (`R21`), and aligned `mcp-app-development` / `swarm` mount status in `5A` |
| 07 | 2026-11-30 | antigravity | R39 | Added Gate 5 (Pre-Install Security & Work-PC Stdlib Gate: `validate_pass.py --vet-skill` + zero-leak `.env` presence checks) to §4 |
| 08 | 2026-12-06 | antigravity | R5 | Added `/build_slice` (`10` custom global skills, `96` total / `85` unique) across Sections 1, 2, 2a, 3, 3a, and 5B, and updated `/audit_code` (Fowler 10 smells), `/ambition_upgrade` (`grill` mode), and `/eng_review` (Facts vs. Decisions, Prototype-before-Spec, `*_tasks.md`) |
| 09 | 2026-12-06 | antigravity | R7 | Aligned `/create_project`, `/eng_review`, `/aar`, and `N3` wording with Contract `v8.4.1` |
| 10 | 2026-12-06 | antigravity | R3 | Added manual-only `/upgrade_project` (`11` custom skills, `97` total / `86` unique), split `/create_project` to new-only (`--init`), and aligned `/eng_review` to `docs/<prefix>_spec.md` (`v8.4.3`) |
| 11 | 2026-12-18 | antigravity | R52 | Added auto-triggered `ui_design` (`12` custom skills, `98` total / `87` unique) across Sections 1, 2, 3, 3a, and 5B as co-trigger partner to `generative_ui` |
