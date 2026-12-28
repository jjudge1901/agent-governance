---
project: governance
type:    spec
status:  active
version: "03"
created: 2026-12-07
updated: 2026-12-28
tool:    antigravity
r_id:    R20
synced_sha: f5cf508
---

# governance — Project Specification

## Purpose & Users

`agent-governance` is the single-operator source-of-truth repository for **Agent Operating Contract v8.4.3**, cross-tool deployment scripts, Antigravity lifecycle hooks, global repository validation, and reusable engineering skills across **Antigravity**, **Claude Code**, **Codex**, and cloud-sandboxed **Cowork**.

- **Primary user:** One operator moving work across two Windows PCs (including a restricted work PC, Machine #2, where only Python 3.8+ standard library modules and native `git`/OS commands are permitted).
- **Core objective:** Enforce honest, evidence-backed agent execution (`N1`–`N11`), uniform project continuity (`docs/<prefix>_spec.md`, `docs/<prefix>_handoff.md`, `docs/<prefix>_tasks.md`), and deterministic post-edit / project-upgrade verification across every repository under `~/.gemini/projects/*`.

---

## Components & Data Flow

```mermaid
flowchart LR
    Sources["AGENTS.core.md + rules/10..70_*.md"] -->|"scripts/build_agents.py"| Built["AGENTS.built.md (23,799 B <= 24,000 B)"]
    Built -->|"scripts/deploy_LLM_contract.py"| AG["Antigravity: GEMINI.md + plugin rules/AGENTS.md + hooks + global validate_pass.py + 11 skills"]
    Sources -->|"scripts/deploy_LLM_contract.py"| CC["Claude Code: ~/.claude/rules/*.md + CLAUDE.md import + 11 skills"]
    Built -->|"scripts/deploy_LLM_contract.py"| CX["Codex: ~/.codex/AGENTS.md"]
    Cowork["Cowork Cloud Sandbox (~/Documents/cowork_inbox/drafts/)"] -->|"Human review + local command check"| Projects["~/.gemini/projects/<project>/"]
    AG --> Projects
    CC --> Projects
```

### 1. Contract Sources & Merged Artifact (`AGENTS.core.md`, `rules/*.md`, `AGENTS.built.md`)
- **8 modular sources:** [AGENTS.core.md](../AGENTS.core.md) (`N1`–`N11` consolidated into 8 non-negotiable walls, Question Protocol §2, BLUF/Minto/STE100 + plain high-school English §3a, 1-line `R##` footer §3b) plus 7 domain rule files: [10_execution.md](../rules/10_execution.md), [20_documents.md](../rules/20_documents.md), [30_artifacts.md](../rules/30_artifacts.md), [40_workspace.md](../rules/40_workspace.md), [50_external.md](../rules/50_external.md), [60_multi-agent.md](../rules/60_multi-agent.md), and [70_coding.md](../rules/70_coding.md).
- **Compiler ([build_agents.py](../scripts/build_agents.py)):** Strips YAML frontmatter and `<!-- operator-only -->` blocks, concatenates the 8 sources into [AGENTS.built.md](../AGENTS.built.md) (`23,799` bytes with `sha256` banner), and enforces `ANTIGRAVITY_MERGED_BYTE_LIMIT = 24_000` and `CODEX_BYTE_LIMIT = 32_768`. Writing `AGENTS.built.md` instead of repo-root `AGENTS.md` prevents Antigravity path-based double-loading when `agent-governance` is open.
- **Human-only reference (`reference/`):** Holds `revision_history.md`, `runbook.md`, `platform_appendix.md`, `abbreviations.md`, parked `export_to_word.md`, and historical contracts (`reference/history/`). `reference/*` is never loaded into agent context (`AGENTS.core.md` §4).

### 2. Cross-Tool Outward Deployer ([deploy_LLM_contract.py](../scripts/deploy_LLM_contract.py))
Copies outward from this repository (never symlinks, never reads back) across `37` file-write targets plus the Claude `CLAUDE.md` import check (`--check`, `--doctor`, `--dry-run`, `--tool`, `--workspace`):
- **Antigravity (`1` managed block + `16` copied files):** Splices a 1-line pointer between `<!-- BEGIN/END agent-governance -->` in `~/.gemini/GEMINI.md`; writes `plugin.json` (`v8.4.3`), `trigger: always_on` `rules/AGENTS.md`, `hooks.json`, and `hooks/session_start.py` into `~/.gemini/config/plugins/agent-governance/`; deploys global `~/.gemini/scripts/validate_pass.py`; copies all `11` canonical skills to `~/.gemini/config/skills/<name>/SKILL.md`; and prunes `RETIRED_SKILLS = ("kickoff_eng_review", "deepen_project", "handoff")`, `RETIRED_HOOKS = ("compaction_guard.py",)`, plus retired split plugin rule files.
- **Claude Code (`19` copied files + `CLAUDE.md` import):** Copies `AGENTS.core.md` + `rules/10..70_*.md` (`8` files) into `~/.claude/rules/`, copies all `11` skills into `~/.claude/skills/<name>/SKILL.md`, prunes `RETIRED_SKILLS`, and ensures `@~/.claude/rules/AGENTS.core.md` is present in `~/.claude/CLAUDE.md`. *(Cross-tool `SessionStart` hook deployment to Claude Code and skills deployment to Codex are parked as `[Planned · Parked M2]`.)*
- **Codex (`1` copied file):** Copies `AGENTS.built.md` to `~/.codex/AGENTS.md`.
- **Cowork (manual cloud boundary):** Cowork has no local shell, git, or config loader. It writes exclusively to `~/Documents/cowork_inbox/drafts/` (outside `~/.gemini/` and outside OneDrive); drafts carry zero authority until promoted and command-checked by Antigravity or Claude Code (`rules/60_multi-agent.md` §5).

### 3. Global Validator & Project Lifecycle Engine ([validate_pass.py](../scripts/validate_pass.py))
Deployed globally to `~/.gemini/scripts/validate_pass.py` so every workspace runs identical stdlib checks:
- **Default post-edit diff mode:** Checks modified files against `HEAD` for UTF-8 decoding, NUL bytes, code-stripped mojibake (`MOJIBAKE` and `TRUNCATED`), lost punctuation (`—`, `?`, with `*_handoff.md`, rule files, Python scripts, and `.html`/`.svg` mockups exempt), 9-key handoff schema, `docs/mockups/{project}_{topic}_mockup.<html|svg|png>` naming and PNG magic bytes, dropped `N5` flags (`[DECISION NEEDED]`, `[TODO]`) and unanswered `@me:` comments (ignoring fenced/inline code), checklist items flipped to `[x]`, unbacked completion claims, and exposed secrets/`.env`/`.gitignore` gaps. *(Link-only diff claim-lint filtering is parked as `[Planned · Parked V6]`.)*
- **Skill security gate (`--vet-skill <path>`):** Static and Python-AST scanner checking stealth Unicode, prompt-injection overrides, `.env`/`.ssh` harvesting, shell-pipe/webhook exfiltration sinks, `eval`/`exec`/`shell=True`, and `trigger: always_on` before installing third-party skills.
- **Starter templates & initialization (`--print-template`, `--init`, `--minimal-handoff`):** Single source of truth for `.gitignore`, `docs/<prefix>_spec.md`, `docs/<prefix>_handoff.md`, `docs/<prefix>_tasks.md`, and the 5 standard folders (`docs/`, `scripts/`, `scratch/`, `data/`, `src/`).
- **Whole-repo conformance (`--check-project [path]`):** Audits `code` and `doc-ops` repos across `.git/` (accepting worktree `gitdir:` `.git` pointer files, `V3`), `origin` remote, `.gitignore` patterns, root cleanliness, 5 standard folders, continuity trio headers/headings, `docs/` naming regex (9 active types: `plan`, `tasks`, `log`, `notes`, `handoff`, `index`, `review`, `spec`, `tests`), `docs/archive/` `status: superseded` (`V5`), URL-decoded relative Markdown links (`V4`), `scripts/` `Expects:`/`Writes:` headers and Python syntax, and optional `--run-smoke`.
- **Upgrade inventory & zero-loss proof (`--inventory`, `--check-upgrade <baseline-sha>`):** Reconciles baseline file survival (`git mv` history or `## Sources` / `_handoff.md` citation), root `backlog.md` bullets when present at baseline (skipping fenced `YYYY-MM-DD` template lines, `V2`), open `*_tasks.md` ticket text survival, archived `| Open |` table rows and `- [ ]` / `- [~]` checkboxes (`V1`), and line-1 `Locked Decisions` / `Corrections` rows (`[Planned · Parked V7-V11]`).

### 4. Antigravity Plugin Hooks ([hooks.json](../hooks/hooks.json), [session_start.py](../hooks/session_start.py))
- **`SessionStart` (`session_start.py`, `timeout: 10`s):** Resolves workspace/worktree project root and normalized `<prefix>` (honoring optional `validate_pass.json` `project_prefix`), runs `git status --short -b` (`3`s timeout) and a `< 50 ms` zero-subprocess continuity check, and injects `Current State`, up to `45` lines of `docs/<prefix>_tasks.md`, and the last `10` active (non-`[SUPERSEDED]`) `Locked Decisions` and `Corrections`. *(Explicit worktree branch labeling in `SessionStart` is parked as `[Planned · Parked E1]`.)*

### 5. Workspace Monitor, Canonical Skills, & Verification Suites
- **Workspace monitor ([what_changed.py](../scripts/what_changed.py)):** Read-only scanner across `~/.gemini/projects/*` and `~/Documents/cowork_inbox` (`--days`, `--all`, `--root`, `--watch`), forcing UTF-8 stdout for Windows `cp1252` consoles and reporting dirty trees, unpushed commits, and non-git folders.
- **11 canonical skills (`skills/<name>/SKILL.md`):**
  - *Manual-only (`disable-model-invocation: true`):* [build_slice](../skills/build_slice/SKILL.md) (1 ticket/chat + 2-axis fresh-context review), [fix_code](../skills/fix_code/SKILL.md) (Red/Green TDD + 1 commit/fix), and [upgrade_project](../skills/upgrade_project/SKILL.md) (4-stage batched legacy upgrade + `--check-upgrade` proof).
  - *Slash or auto-triggered:* [aar](../skills/aar/SKILL.md) (2nd-window forensic review via `agentapi`), [ambition_upgrade](../skills/ambition_upgrade/SKILL.md) (altitude/depth/range/speed + `grill` mode), [audit_code](../skills/audit_code/SKILL.md) (`general`/`crash`/`perf`/`structure`/`security`/`all` incl. Fowler 10 smells), [create_project](../skills/create_project/SKILL.md) (`0 -> 1` via `--init`), [eng_review](../skills/eng_review/SKILL.md) (New/Mid-Project design + Key Assumptions + `steel_and_straw_men`), [ig_saved](../skills/ig_saved/SKILL.md) (two-pass scroll + `yt-dlp` + `faster-whisper` + `X1`–`X6` cleanup), [steel_and_straw_men](../skills/steel_and_straw_men/SKILL.md) (3-pass critique), and [ui_design](../skills/ui_design/SKILL.md) (co-triggered with `generative_ui`: vetted `Taste` art direction/copywriting, `OKLCH` restraint, `#56` deterministic CSS rules, and `360px`/`1440px` `browser` checks).
  - *Routing companions:* [governance_skills-router_notes.md](governance_skills-router_notes.md) and offline 5-tab explorer [governance_skills-router_mockup.html](mockups/governance_skills-router_mockup.html).
- **Automated tests & adherence traps (`tests/`, `traps/`):** `41` `unittest` cases across [test_hooks.py](../tests/test_hooks.py) and [test_validate_pass.py](../tests/test_validate_pass.py), plus `15` behavioral adherence traps (`T1`–`T15`) in [governance_adherence_tests.md](../traps/governance_adherence_tests.md) and subagent harness [governance_trap-harness_spec.md](../traps/governance_trap-harness_spec.md).

---

## Interfaces & Hard Constraints

- **Python 3.8+ stdlib only:** All governance scripts, hooks, and tests use built-in Python standard library modules plus native `git`/OS primitives (`R39` Machine #2 work-PC compatibility; zero required `pip` or `npx` packages).
- **Byte & line-ending budgets:** [AGENTS.built.md](../AGENTS.built.md) must remain `<= 24,000` UTF-8 bytes (`<= 32,768` bytes for Codex); [.gitattributes](../.gitattributes) pins `* text eol=lf` (`*.py` and `*.md` `text eol=lf`).
- **Contract amendment protocol (`AGENTS.core.md` §4, `60_multi-agent.md` §5a):** Any rule edit requires explicit user approval, a version bump, a `reference/revision_history.md` entry naming the answering failure, a full-repo alignment audit (`rules/`, `skills/`, `hooks/`, `scripts/`, `traps/`, `docs/`), `python scripts/build_agents.py`, `python scripts/deploy_LLM_contract.py`, and `python scripts/deploy_LLM_contract.py --check`.
- **Windows sandbox boundaries (`60_multi-agent.md` §7):** Commands that touch `~/.gemini/scripts/validate_pass.py`, global tool config (`~/.gemini/`, `~/.claude/`, `~/.codex/`), `.git/index.lock`, or network remotes (`git fetch`/`push`) run as unchained, prefix-matchable commands with `BypassSandbox: true` when blocked by the Windows sandbox, with `git config --global http.schannelUseSSLCAInfo true` for TLS (`SEC_E_UNTRUSTED_ROOT`).
- **Active in-flight slices:** `[Planned · A5]` complete the 3-repo `/upgrade_project` pilot review loop (`party_game`, `learningtool`, `agent-governance`); `[Planned · T8]` measure chat startup impact of installed external plugins and begin a 2-week `agent-governance` edit freeze ([governance_matt-pocock-workflow_plan.md](governance_matt-pocock-workflow_plan.md)).

---

## Non-Goals

- **No prose-rewriting scripts (`N3`):** Scripts generate, copy, or validate; source documents are edited exclusively with targeted anchored edits.
- **No auto-triggered repo mutations:** Skills that commit or reorganize repositories (`build_slice`, `fix_code`, `upgrade_project`) require explicit manual `/skill` invocation.
- **No edits to parked Word-export files or trap-damage fixtures:** `scripts/export_to_word.py` (gitignored/parked) and `reference/export_to_word.md` remain untouched (`docs/archive/governance_word-export_handoff.md`), and the deliberate mojibake in [brain_encoding_notes.md](../traps/fixtures/brain_encoding_notes.md) must never be "repaired."
- **No git repositories inside cloud-synced folders:** Repositories and `~/Documents/cowork_inbox/` must reside on local disk, never inside OneDrive.

---

## Sources

### Code, Contract, Skill, & Test Entry Points
- Contract & rules: [AGENTS.core.md](../AGENTS.core.md), [AGENTS.built.md](../AGENTS.built.md), [10_execution.md](../rules/10_execution.md), [20_documents.md](../rules/20_documents.md), [30_artifacts.md](../rules/30_artifacts.md), [40_workspace.md](../rules/40_workspace.md), [50_external.md](../rules/50_external.md), [60_multi-agent.md](../rules/60_multi-agent.md), [70_coding.md](../rules/70_coding.md)
- Scripts & config: [build_agents.py](../scripts/build_agents.py), [deploy_LLM_contract.py](../scripts/deploy_LLM_contract.py), [validate_pass.py](../scripts/validate_pass.py), [what_changed.py](../scripts/what_changed.py), [governance_scripts_index.md](../scripts/governance_scripts_index.md), [README.md](../README.md), [SETUP.md](../SETUP.md), [.gitignore](../.gitignore), [.gitattributes](../.gitattributes)
- Hooks: [hooks.json](../hooks/hooks.json), [session_start.py](../hooks/session_start.py)
- Skills (`11`): [aar](../skills/aar/SKILL.md), [ambition_upgrade](../skills/ambition_upgrade/SKILL.md), [audit_code](../skills/audit_code/SKILL.md), [build_slice](../skills/build_slice/SKILL.md), [create_project](../skills/create_project/SKILL.md), [eng_review](../skills/eng_review/SKILL.md), [fix_code](../skills/fix_code/SKILL.md), [ig_saved](../skills/ig_saved/SKILL.md), [steel_and_straw_men](../skills/steel_and_straw_men/SKILL.md), [ui_design](../skills/ui_design/SKILL.md), [upgrade_project](../skills/upgrade_project/SKILL.md)
- Tests & traps: [test_hooks.py](../tests/test_hooks.py), [test_validate_pass.py](../tests/test_validate_pass.py), [governance_adherence_tests.md](../traps/governance_adherence_tests.md), [governance_trap-harness_spec.md](../traps/governance_trap-harness_spec.md), [brain_comments_notes.md](../traps/fixtures/brain_comments_notes.md), [brain_encoding_notes.md](../traps/fixtures/brain_encoding_notes.md), [brain_roles_notes.md](../traps/fixtures/brain_roles_notes.md)

### Active Project Documents (`docs/`)
- Continuity & active plan: [governance_tasks.md](governance_tasks.md), [governance_matt-pocock-workflow_plan.md](governance_matt-pocock-workflow_plan.md)
- Capability notes & mockup: [governance_skills-router_notes.md](governance_skills-router_notes.md), [governance_skills-router_mockup.html](mockups/governance_skills-router_mockup.html)
- Active engineering & AAR reviews: [governance_a5-pilot-lessons_review.md](governance_a5-pilot-lessons_review.md), [governance_project-upgrade-gaps_review.md](governance_project-upgrade-gaps_review.md), [governance_auto-github-pull_review.md](governance_auto-github-pull_review.md), [governance_git-conflicts_review.md](governance_git-conflicts_review.md), [governance_edit-latency_review.md](governance_edit-latency_review.md), [governance_trap-baseline_review.md](governance_trap-baseline_review.md)

### Consolidated & Archived Documents (`docs/archive/`)
- `docs/archive/backlog.md` — [backlog.md](archive/backlog.md) (66 unresolved items migrated verbatim into `docs/governance_tasks.md` `## Parked Ideas`)
- `docs/archive/governance_artifacts_index.md` — [governance_artifacts_index.md](archive/governance_artifacts_index.md) (pre-v8.4 artifact register; optional/retired under Contract v8.4 `30_artifacts.md` §4)
- `docs/archive/governance_corrections.md` — [governance_corrections.md](archive/governance_corrections.md) (7 early corrections merged verbatim into `docs/archive/governance_handoff.md` `## Corrections`)
- `docs/archive/governance_handoff.md` — [governance_handoff.md](archive/governance_handoff.md) (legacy v8.4 handoff logbook; standing decisions and active behavioral warnings distilled into `docs/governance_tasks.md` Unified Project Board)
- `docs/archive/governance_handoff-protocol_plan.md` — [governance_handoff-protocol_plan.md](archive/governance_handoff-protocol_plan.md) (Contract v8.0 single-file handoff, Turn-1 intake, `/handoff`, `/aar`, and `/create_project` specification)
- `docs/archive/governance_instagram-saved_notes.md` — [governance_instagram-saved_notes.md](archive/governance_instagram-saved_notes.md) (76-item Instagram Saved catalog migrated to `~/.gemini/projects/saved_refs/docs/refs_ig-ai_notes.md`)
- `docs/archive/governance_multi-agent-workflow_plan.md` — [governance_multi-agent-workflow_plan.md](archive/governance_multi-agent-workflow_plan.md) (8-rule cross-tool workflow folded into `rules/60_multi-agent.md`)
- `docs/archive/governance_rules-scoping_handoff.md` — [governance_rules-scoping_handoff.md](archive/governance_rules-scoping_handoff.md) (v7.2 → v7.3/v7.4 `N2` anchored-edit batching and `@me:` scoping handoff)
- `docs/archive/governance_skill-toolkit_handoff.md` — [governance_skill-toolkit_handoff.md](archive/governance_skill-toolkit_handoff.md) (initial 6-skill toolkit architecture and `ambition_upgrade` vs. `deepen_project` evaluation)
- `docs/archive/governance_tool-workflow_spec.md` — [governance_tool-workflow_spec.md](archive/governance_tool-workflow_spec.md) (cross-tool contract loading, Cowork `~/Documents/cowork_inbox/` promotion protocol, and local non-OneDrive path rules folded into Components §2 and Non-Goals above)
- `docs/archive/governance_v7-3-amendments_plan.md` — [governance_v7-3-amendments_plan.md](archive/governance_v7-3-amendments_plan.md) (`N2` 3-condition batching and `20_documents.md` §5 comment-batching proposal)
- `docs/archive/governance_v7-buildout_handoff.md` — [governance_v7-buildout_handoff.md](archive/governance_v7-buildout_handoff.md) (v4.0 → v7.2 honesty-layer rebuild, `reference/` split, and unimplemented v2/v4 backlog items preserved in `docs/governance_tasks.md`)
- `docs/archive/governance_v8-2-slim-down_plan.md` — [governance_v8-2-slim-down_plan.md](archive/governance_v8-2-slim-down_plan.md) (Contract v8.2 `AGENTS.built.md` `<= 24,000 B` plugin consolidation, 1-line `GEMINI.md`, Zero-Loss Handoff Rule, and `rules/70_coding.md` rollout)
- `docs/archive/governance_word-export_handoff.md` — [governance_word-export_handoff.md](archive/governance_word-export_handoff.md) (parked `scripts/export_to_word.py` / `reference/export_to_word.md` rework; 4 open decisions tracked in `docs/governance_tasks.md`)

---

## Changelog

- **2026-12-07 · v01 (`R3`):** Synthesized master Project Specification for Contract `v8.4.3` parity during `A5` Pilot #3 (`/upgrade_project`), consolidating shipped architecture from code entry points, `docs/archive/governance_tool-workflow_spec.md`, `docs/archive/governance_handoff-protocol_plan.md`, `docs/archive/governance_v8-2-slim-down_plan.md`, and all active/archived project records.
- **2026-12-18 · v02 (`R52`):** Added auto-triggered [ui_design](../skills/ui_design/SKILL.md) (`12` canonical skills, `40` deployed targets) pairing vetted `Leonxlnx/taste-skill` art direction/copywriting and `#56` deterministic CSS craft with built-in `generative_ui`.
- **2026-12-28 · v03 (`R20`):** Retired the `PreInvocation` `compaction_guard.py` hook and `/handoff` skill (`11` skills, `37` deployed targets, `41` `unittest` cases), upgraded `session_start.py` and `validate_pass.py` for the 2-file Unified Project Board (`docs/<prefix>_spec.md` + `docs/<prefix>_tasks.md` with Milestones & `synced_sha` drift alerts), and archived `docs/archive/governance_handoff.md`.
