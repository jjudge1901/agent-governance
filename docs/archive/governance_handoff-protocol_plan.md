---
project: governance
topic:   handoff-protocol
type:    plan
status:  superseded
version: "09"
created: 2026-10-30
updated: 2026-11-01
tool:    antigravity
r_id:    R10
---

# Unified Single-File Handoff & After-Action Review (AAR) Protocol — Specification & Implementation Record for Contract v8.0

## 1. Objective and Origins

This plan documents the specification, contract diffs, validator updates, and `/handoff` + `/aar` + `/create_project` skill definitions applied in the **Contract v8.0** release. It synthesizes two external workflows with empirical findings from `agent-governance` (`docs/governance_edit-latency_review.md` and `docs/governance_corrections.md`):

1. **Video #1 — Intra-Session Compaction Continuity ([Dylan Davis, *ChatGPT & Claude Quietly Forget Mid-Task. One File Fixes It*](https://www.youtube.com/watch?v=Qta08CEKlnQ)):**
   - Long-running conversations silently compress older turns into a summary that keeps *what* you are working on but drops *why* decisions were made, *which* options were rejected, and *why* the user corrected the agent.
   - Logging one dense line per settled decision (`what + why | ruled out + why`) and one dense line per correction (`what you did | correction + why | rule`) immediately when they happen—and re-reading that file at session start and after compaction—prevents silent regression.
2. **Video #2 — Cross-Tool & Round-Trip Blocker Handoffs ([Paul J Lipsky, *The 7 ChatGPT Work Skills I Use Every Day*](https://youtu.be/Dkdgut6i2xY), Chapter 4 `Handoff` at `7:39–8:53`):**
   - A handoff between tools (or when bouncing a stuck problem to a second AI and back) requires five elements: (1) project `Goal`, (2) what is done (`State`), (3) decisions made (`Locked Decisions`), (4) `Files` or links needed, and (5) `Next step` (plus `Blocked by` and `Do not`).
   - Packaging the workflow as an on-demand `/handoff` skill alongside the standing contract rules lets the user trigger a clean checkpoint at any moment.

---

## 2. Canonical File Format (`docs/{project}_handoff.md`)

Every project under `~/.gemini/projects/<project>/` maintains a single continuity file at `docs/{project}_handoff.md` with three sections and **no artificial line cap**:

```markdown
# {project} — Handoff

## Current State — R## · YYYY-MM-DD HH:MM · <tool>
Goal:       <one-sentence project or task objective>
State:      <where work actually stands, with N4 command/output evidence>
Files:      <key repo files and links the next session must read first>
Next step:  <the single concrete next action>
Blocked by: <open flags, 3-strike blocker details, or none>
Do not:     <anything the next agent must not touch, and why>

## Locked Decisions
- [YYYY-MM-DD] | R## | <what was decided and why> | <what was ruled out and why>

## Corrections
- [YYYY-MM-DD] | R## | <what you did> | <the correction and reason given> | <rule ID or "new">
```

### Operational Safeguards (Locked in `R16`–`R21`)

1. **Four-Trigger Session Lifecycle (`rules/60_multi-agent.md` §6–§7):**
   - **Start of session (`R1`):** Read `docs/{project}_handoff.md` before acting (`Current State`, `Locked Decisions`, and `Corrections`). Check `Locked Decisions` before asking any question (`AGENTS.core.md` §2).
   - **Mid-session (immediate append):** When a design choice, scope boundary, or rejection is settled, append 1 line to `## Locked Decisions` in that same run. When the user corrects you, append 1 line to `## Corrections` before continuing. Under N8, logging a run's own decision or correction is part of that run's concern.
   - **Post-compaction / truncation:** Re-read `AGENTS.core.md` and `docs/{project}_handoff.md` before the next edit.
   - **On stop, 3-strike blocker (`10_execution.md` §3), or tool switch:** Overwrite `## Current State` in place with current system time (`date +"%F %H:%M"` or `Get-Date -Format "yyyy-MM-dd HH:mm"`) and commit (`60_multi-agent.md` §2).
2. **Exemption from Per-Append Ceremony (`rules/30_artifacts.md` §2–§4):**
   - `docs/{project}_handoff.md` is registered once in `docs/{project}_artifacts_index.md` on creation.
   - Routine updates (`Current State` overwrites and 1-line appends to `Locked Decisions` or `Corrections`) do **not** bump frontmatter `version:`, do **not** append rows to `## Revision history`, do **not** require `scratch/` backup copies, and do **not** trigger a second-file edit to `{project}_artifacts_index.md`. Git history (`git log -p docs/{project}_handoff.md`) is its audit trail.
3. **No 100-Line Cap (`R19`):**
   - `read_file` reads 800 lines (`46,080` bytes) in one call. A hard 100-line cap incentivizes agents to delete or summarize older decisions and corrections (violating N3/N5). In-place `Current State` replacement plus 1-line-per-entry formatting keeps the file compact without destructive pruning.

---

## 3. Contract Edits for v8.0 (`<= 32,768` Bytes in `AGENTS.md` — Applied)

> **Status (`R10`, 2026-11-01):** All contract, script, and skill edits in §3 and §4 below are applied, verified (`AGENTS.md` = `32,682 / 32,768` bytes), and deployed across all 27 targets.

Current `AGENTS.md` size in v7.8 is **`32,747 / 32,768` bytes** (`21 bytes` headroom, checked via `python scripts/build_agents.py --check`). Merging `30_artifacts.md` §5 and §6 and tightening `60_multi-agent.md` §6–§7 achieves a **net byte reduction (~150 bytes saved)** while adding all new requirements.

### 3.1 `rules/30_artifacts.md` (`Refactor` — Merge §5 and §6, Renumber §7 → §6)

- **In §1 (`Naming`, lines 38–39):**
  - Replace:
    ```markdown
    **The topic field is optional for per-project singletons** — `{project}_corrections.md`
    (§5) and `{project}_handoff.md` (§6). Everything else carries all three fields.
    ```
  - With:
    ```markdown
    **The topic field is optional for `{project}_handoff.md` (§5).** Everything else carries
    all three fields.
    ```
- **In §5 and §6 (lines 105–145):** Merge into a single **§5. Project handoff: state, decisions, and corrections (REQUIRED)**:
  ```markdown
  ## 5. Project handoff: state, decisions, and corrections (REQUIRED)

  Work moves across sessions, compactions, and tools (`Antigravity`, `Claude Code`,
  `Codex`). Each project keeps one live continuity file: `docs/{project}_handoff.md`.
  Register it once in `{project}_artifacts_index.md`; routine updates are exempt from
  §2–§4 frontmatter bumps, revision-history rows, `scratch/` backups, and index edits
  (`git log` is its history).

  ```
  ## Current State — R## · YYYY-MM-DD HH:MM · <tool>
  Goal:       <one-sentence project or task objective>
  State:      <where work actually stands, with N4 evidence>
  Files:      <key files and links the next session must read first>
  Next step:  <the single concrete next action>
  Blocked by: <open flags, 3-strike blocker details, or none>
  Do not:     <anything the next agent must not touch, and why>

  ## Locked Decisions
  - [YYYY-MM-DD] | R## | <what was decided and why> | <what was ruled out and why>

  ## Corrections
  - [YYYY-MM-DD] | R## | <what you did> | <the correction and why> | <rule or "new">
  ```

  - **Start of any run (`R1`) and after compaction:** Read `{project}_handoff.md` first.
    If `Next step` conflicts with the user's prompt, ask (core §2).
  - **During a run:** Append 1 line to `Locked Decisions` when a decision is settled,
    and 1 line to `Corrections` before continuing whenever the user corrects you.
    Repeated `"new"` corrections signal a missing contract rule.
  - **Before stopping, hitting a 3-strike blocker, or switching tools:** Overwrite
    `Current State` in place using the system clock (`date +"%F %H:%M"`).
  ```
- **Renumber §7 (`Versioning`) to §6.**

### 3.2 `rules/60_multi-agent.md` (`Revise` — §1 Turn-1 Intake Gate, §4 Shared Carve-Out, §6–§7 Lifecycle, and §9 `/create_project` Prompt)

- **In §1 (`Where work lives and Turn-1 intake`, lines 12–25):**
  - Explicitly state that `agent-governance` is the global rule library, never the default project.
  - Add the **Turn-1 (`R1`) Intake Gate**: Unless `R1` names a project or slash command, make **zero file reads** and ask via `[DECISION NEEDED]` (core §2): **A) Quick/General Chat** (answer directly; no repo writes, handoff reads, or `R##` table), **B) Existing Project (`<name>`)** (run `/create_project <name>` if scaffold is missing, then read `docs/<name>_handoff.md` and `docs/<name>_artifacts_index.md` — the project register), or **C) New Project (`<name>`)** (run `/create_project <name>` to create `.git/` and the 5 folders).
- **In §4 (`Whoever started a file keeps editing it`, lines 40–46):** Add:
  `Shared continuity files (docs/<project>_handoff.md, docs/<project>_artifacts_index.md, backlog.md) are updated by whichever tool is active.`
- **In §6 (`One task per session`, lines 63–70) and §7 (`Write a handoff whenever you stop`, lines 71–79):**
  - Update §6 line 69 to:
    `After any truncation or summarisation, re-read AGENTS.core.md and docs/<project>_handoff.md before the next edit.`
  - Update §7 to reference `30_artifacts.md` §5 (`Goal / State / Files / Next step / Blocked by / Do not` + immediate `Locked Decisions` and `Corrections` appends) and include mid-task 3-strike blocker handoffs between tools.
- **In §9 (`For the operator — what to say`, lines 106–136, stripped from `AGENTS.md`):**
  - Loop `/create_project <name>` into both the **existing-project startup prompt** (`If the project folder or required scaffold is missing, launch /create_project <name> first; otherwise read docs/<name>_handoff.md...`) and the **new-project prompt** (`Run /create_project <name> to scaffold projects/<name>/ with all 5 subfolders and required .md files`).

### 3.3 `rules/40_workspace.md` (`Revise` — §1 Full 5-Subfolder Scaffold via `/create_project`)

- Replace §1 (`Project scaffold`, lines 8–21) so `/create_project <name>` creates `.git/`, `.gitignore`, `backlog.md`, and all 5 standard subfolders up front with tracked starter files (`docs/<project>_artifacts_index.md`, `docs/<project>_handoff.md`, `scripts/<project>_scripts_index.md`, and `.gitkeep` in `scratch/`, `data/`, and `src/`) instead of leaving folders uncreated or empty (so Git tracks the full folder tree across machines and agents never invent custom folder names).

### 3.4 `AGENTS.core.md` (`Revise` — N8 Bookkeeping Note and Version Bump)

- Bump header version to `8.0` (when the full v8.0 rollup is applied).
- In **N8 (`One concern per run`)**, append: `Logging a run's own decisions or corrections in {project}_handoff.md is part of that concern.`

### 3.5 `scripts/deploy_LLM_contract.py` (`Revise` — Fast Turn-1 Intake Gate & Cold-Start Speed Fix in Global Pointer Block)

- In `WHEN`, scope `10_execution.md` and `60_multi-agent.md` to project sessions (`planning, scoping, or verifying any project task` and `project sessions, tool switches, handoffs, or multi-machine work`) and update `WHEN["30_artifacts.md"]` to `"naming, creating, or updating any artifact or handoff"`.
- In `gemini_block()`, place the **Turn-1 (`R1`) Session Intake Gate (CRITICAL — zero upfront file reads)** at the top of `~/.gemini/GEMINI.md` so any new chat (in `Projects` or `Conversations`) makes zero `read_file` calls before asking `A) Quick/General Chat`, `B) Existing Project (<name>)`, or `C) New Project (<name>)` (auto-running `/create_project` to create `.git/` and the 5 folders), never assumes `agent-governance` is the default project (noting `governance_*` for `agent-governance` artifacts), and skips redundant `AGENTS.core.md` / `rules/*.md` reads when `AGENTS.md` is already preloaded in `<user_rules>`.
- Extend `plan()`, `doctor()`, and `main()` so `deploy_LLM_contract.py` also installs and `--check`s all 9 skills (`skills/<name>/SKILL.md`) into `~/.gemini/config/skills/<name>/SKILL.md` and `~/.claude/skills/<name>/SKILL.md` for single-command multi-machine parity (`60_multi-agent.md` §8).

### 3.6 `scripts/validate_pass.py` (`Revise` — Punctuation Exemption & Schema Lint)

- **Exempt `*_handoff.md` from `PUNCT` count-decrease failures (lines 118–122):**
  Overwriting `## Current State` in place changes the number of em dashes (`—`) and question marks (`?`) relative to `HEAD`. Skip the `PUNCT` loop when `path.endswith("_handoff.md")` (while keeping `MOJIBAKE`, `NUL`, `MARKERS` N5, and user-comment checks active).
- **Schema check on modified `*_handoff.md` files:**
  When `path.endswith("_handoff.md")`, verify presence of `## Current State`, `Goal:`, `State:`, `Files:`, `Next step:`, `Blocked by:`, `Do not:`, `## Locked Decisions`, and `## Corrections`.

### 3.7 `rules/30_artifacts.md` (`Add` — 3-Line After-Action Review `/aar` Hook in §5)

To keep compiled `AGENTS.md <= 32,768` bytes while wiring `/aar` into the contract, append this 3-line bullet to `rules/30_artifacts.md` §5 (`Project handoff: state, decisions, and corrections`):
```markdown
- **After-Action Review (`/aar`):** On a recurring bug, 3-strike recovery, or major milestone, run `/aar` (`skills/aar/SKILL.md`: 2-line Launch Mode in the active chat -> interactive Review Mode in a second window) to route `OBSERVED / REPORTED / INFERRED / UNKNOWN` findings into `{project}_handoff.md`, `backlog.md`, `{project}_{topic}_spec.md`, or staged core §4 rule proposals.
```

---

## 4. Staged `/handoff` and `/aar` Skill Specifications (`skills/handoff/SKILL.md` & `skills/aar/SKILL.md`)

When built in a dedicated skill pass (installed to `~/.claude/skills/<name>/SKILL.md` and `~/.gemini/config/skills/<name>/SKILL.md`), `/handoff` executes four deterministic steps:

1. **Locate or create `docs/{project}_handoff.md`** in the active project repository.
2. **Audit the current session since the last handoff update:**
   - Append any unlogged settled decisions to `## Locked Decisions` (`- [YYYY-MM-DD] | R## | <decision + why> | <ruled out + why>`).
   - Append any unlogged user corrections to `## Corrections` (`- [YYYY-MM-DD] | R## | <what you did> | <correction + why> | <rule ID or "new">`).
3. **Overwrite `## Current State`** in place with current system timestamp (`R## · YYYY-MM-DD HH:MM · <tool>`) and all 6 keys (`Goal`, `State` with N4 evidence, `Files`, `Next step`, `Blocked by`, `Do not`).
4. **Run `python scripts/validate_pass.py` and `git status --short`**, then output a 2-line copy-paste prompt for the receiving tool:
   `Work on ~/.gemini/projects/<project>/. Read docs/<project>_handoff.md and docs/<project>_artifacts_index.md and execute its Next step.`

### 4.2 `/aar` Two-Window Skill (`skills/aar/SKILL.md`)

Installed to `skills/aar/SKILL.md`, `~/.gemini/config/skills/aar/SKILL.md`, and `~/.claude/skills/aar/SKILL.md`, adapting MIT Lincoln Lab's After-Action Explanation (`AAE`, 2025) framework and Army `TC 7-0.1`:

1. **Mode 1 (`Launch Mode`, inside an active working chat):**
   - Makes zero file writes and spawns zero background subagents (`N1`, `N8`).
   - Auto-launches a new top-level review conversation in Antigravity via `agentapi new-conversation --model pro --title "AAR: <project> <cutoff>" "/aar review --project <project> --transcript '<transcript-path>' --cutoff <R##> --head <head> --mode <checkpoint|standard|deep> --focus '<focus>'"` with `BypassSandbox: true` on the first call (zero backticks or parentheses so "Always allow" prefix-matches every launch; 2-line copy-paste fallback for tools without `agentapi`) and replies in `<= 2` lines with `[Parent Chat](conversation://<id>)`.
2. **Mode 2 (`Review Mode`, in the second chat window):**
   - **Pass 1 (Immediate Open-Ended Intake — `< 3s`, zero pre-reads and no `Observed Session Spine` dump):** Makes zero `read_file` or `run_command` calls in Pass 1 (`AGENTS.md` is preloaded in `<user_rules>`), outputs a 1-line scope header, and immediately asks the 3 open-ended intake questions (`1. Expected vs. Actual`, `2. Sustains & Improvements`, `3. Repeat Issues`) at the top of the viewport (`TC 7-0.1` anti-anchoring rule), unless `--focus` already specified both the issue/win and target fix.
   - **Pass 2 (Targeted Forensic & Recurrence Scan — Silent, after user replies):** Reads `AGENTS.core.md`, `docs/{project}_handoff.md` (`Current State`, `Locked Decisions`, `Corrections` in full), and `backlog.md`, runs `git log -n 5 --stat <head>`, and inspects `--transcript` (`transcript.jsonl`) via native `read_file` line ranges (avoiding cross-conversation `python -c` sandbox `PermissionError` in `brain/<parent-id>/`). Checks for semantic repeat bugs across `Locked Decisions`, `Corrections`, `backlog.md`, and `git log`.
   - **Pass 3 (Adaptive `1..N` `/grill-me` Diagnostic Interview):** Asks one `[DECISION NEEDED]` question per turn (`### [DECISION NEEDED]` + bold bullets, `(Recommended)` first + `Other: ___` free text) across only the remaining unresolved layers (`Focal Moment`, `6-Part Causal Taxonomy / Counterfactual Win Contrast`, and `Durable Lock-In`), with state-progress anti-loop rules.
   - **Pass 4 (Traceable Routing `E1 -> T1 -> F1 -> A1 -> D1`):** Routes approved findings into `docs/{project}_handoff.md` (**strictly appending to `## Locked Decisions` and `## Corrections` only — never overwriting `## Current State`**), `backlog.md`, `docs/{project}_{topic}_spec.md`, `docs/{project}_{topic}_review.md`, or staged `AGENTS.core.md` §4 rule diffs, then runs `python scripts/validate_pass.py`.

### 4.3 `/create_project` Scaffold & Retrofit Skill (`skills/create_project/SKILL.md`)

Installed to `skills/create_project/SKILL.md`, `~/.gemini/config/skills/create_project/SKILL.md`, and `~/.claude/skills/create_project/SKILL.md`, and looped into `/handoff` (Pass 1 & Pass 4 Resume Prompt) and `/kickoff_eng_review` (Pass 6 Deliver):

1. **New Project Mode (`/create_project <project> [goal]`):**
   - Runs `git init -b main` in `~/.gemini/projects/<project>/` before any file write (`N1`).
   - Creates all 5 standard subfolders (`docs/`, `scripts/`, `scratch/`, `data/`, `src/`) with `.gitkeep` in `scratch/`, `data/`, and `src/` so Git tracks the full folder layout across machines (`60_multi-agent.md` §8).
   - Writes `.gitignore` (ignoring `scratch/*` except `!scratch/.gitkeep`, plus `.env` and `*.backup`), `backlog.md`, `docs/<prefix>_artifacts_index.md`, `docs/<prefix>_handoff.md`, and `scripts/<prefix>_scripts_index.md`.
   - Commits the initial scaffold (`N1`/`N4`), outputs the ready-to-paste project startup prompt (with the `/create_project` fallback loop), and asks via `[DECISION NEEDED]` (`N11`) before running `gh repo create <project> --private --source=. --remote=origin --push`.
2. **Retrofit Mode (`/create_project <existing_project>`):**
   - Non-destructively adds any missing folders or continuity files (`.git/`, `.gitignore`, the 5 subfolders, `backlog.md`, `_artifacts_index.md`, `_handoff.md`, `_scripts_index.md`) to an existing project directory without overwriting existing files (`N3`).

---

## 5. Verification Results for v8.0 Application

- **Verified (`build_agents.py`):** `python scripts/build_agents.py` → `AGENTS.md` generated and `<= 32,768` bytes (`Wrote AGENTS.md: 32682 bytes from 7 sources.`).
- **Verified (`validate_pass.py`):** `python scripts/validate_pass.py` → `0 FAIL` (including after an in-place `Current State` edit on `docs/governance_handoff.md` with fewer `—` or `?` than `HEAD`).
- **Verified (`deploy_LLM_contract.py`):** `python scripts/deploy_LLM_contract.py` and `python scripts/deploy_LLM_contract.py --check` → `All installed copies match the repo.` (across all 27 targets: `GEMINI.md`, 9 Gemini skills, 7 Claude rules, 9 Claude skills, `CLAUDE.md`, and `AGENTS.md`).

**Applied & Verified (`R24` / `R6` / `R3`, 2026-11-01):** `python scripts/build_agents.py` → `Wrote AGENTS.md: 32682 bytes from 7 sources` (`<= 32,768` bytes); `python scripts/deploy_LLM_contract.py --check` → `All installed copies match the repo.` (27 targets); `python scripts/validate_pass.py` → `0 FAIL`.

---

## Revision history

| Version | Date | Tool | R## | Change |
|---|---|---|---|---|
| 01 | 2026-10-30 | antigravity | R22 | Created — staged unified single-file handoff specification (`docs/{project}_handoff.md`), net-zero-byte contract diffs for v8.0, `validate_pass.py` punctuation exemption + schema check, and `/handoff` skill spec |
| 02 | 2026-10-30 | antigravity | R44 | Added §3.7 (3-line Contract v8.0 `/aar` hook in `rules/30_artifacts.md` §5) and §4.2 (`skills/aar/SKILL.md` two-window Launch Mode + Silent Pre-Fetch + Open-Ended Opener + Adaptive `/grill-me` Funnel specification) |
| 03 | 2026-10-30 | antigravity | R12 | Added §4.3 (`skills/create_project/SKILL.md` full 5-subfolder + required `.md` scaffold and retrofit specification) and updated §3.2, §3.3, and §3.5 to loop `/create_project` into `40_workspace.md` §1, `60_multi-agent.md` §9, and `deploy_LLM_contract.py` |
| 04 | 2026-10-30 | antigravity | R5 | Updated §4.2 (`skills/aar/SKILL.md`) from live dogfooding: Mode 1 auto-launches via `agentapi new-conversation`, Mode 2 removes `Observed Session Spine` and opens immediately with 3 open-ended intake questions before targeted `read_file` log scan + `/grill-me` interview, and Pass 4 appends only to `Locked Decisions` / `Corrections` without overwriting `Current State` |
| 05 | 2026-10-30 | antigravity | R5 | Hardened §4.2 (`skills/aar/SKILL.md`) after `/steel_and_straw_men` review: Mode 1 runs `agentapi new-conversation --model pro --title "AAR: <project> <cutoff>" "/aar review ... --transcript '<transcript-path>' ... --focus '<focus>'"` with `BypassSandbox: true` on the first call (backtick-free and parentheses-free for "Always allow" prefix matching), and Mode 2 Pass 1 makes zero `read_file` calls before outputting the 3 intake questions |
| 06 | 2026-11-01 | antigravity | R24 | Promoted status from `draft` to `active` — applied §3.1–§3.7 across `AGENTS.core.md` (`v8.0`), `rules/30_artifacts.md`, `rules/40_workspace.md`, `rules/60_multi-agent.md`, `scripts/deploy_LLM_contract.py`, `scripts/validate_pass.py`, and `reference/revision_history.md`, rebuilt `AGENTS.md` (`32,615 / 32,768` bytes), and deployed to Antigravity, Claude Code, and Codex |
| 07 | 2026-11-01 | antigravity | R6 | Added the Fast Turn-1 (`R1`) Session Intake Gate and Cold-Start Speed Fix (`< 8s`, zero upfront file reads, `agent-governance` never assumed as default project, and `/create_project` 5-folder check) to §3.2 (`rules/60_multi-agent.md` §1), `rules/30_artifacts.md` §5, and §3.5 (`scripts/deploy_LLM_contract.py`), rebuilt `AGENTS.md` (`32,655 / 32,768` bytes), and redeployed across all tools |
| 08 | 2026-11-01 | antigravity | R3 | Added `skills/<name>/SKILL.md` multi-machine deployment and `--check` verification to `scripts/deploy_LLM_contract.py` (27 total targets across Antigravity, Claude Code, and Codex), clarified `governance_*` artifact prefix in `60_multi-agent.md` §1/§9 and `deploy_LLM_contract.py`, cross-referenced `60_multi-agent.md` §1 in `AGENTS.core.md` §3b, and checked off §5 verification items (`AGENTS.md` = `32,682 / 32,768` bytes) |
| 09 | 2026-11-01 | antigravity | R10 | Updated H1 title and §3 heading/note from `Staged Plan` to `Specification & Implementation Record` and updated §4 paths to portable `~/.gemini/projects/<project>/` |
