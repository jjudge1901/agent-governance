# agent-governance

**A cross-tool operating contract, validator, lifecycle hook system, and skill library for AI coding agents — built on Python 3.8+ standard library only.**

`agent-governance` keeps AI agents honest, predictable, and verifiable across **Antigravity**, **Claude Code**, and **Codex**. Instead of scattering ad-hoc prompts across tools and machines, one source-of-truth repository compiles rules within strict host byte limits, deploys them outward across tools, validates every edit for silent damage or secret leaks, and tests behavioral compliance with adversarial traps.

---

## Why This Exists

AI coding agents fail in predictable ways when left without mechanical guardrails:
- **Silent file damage:** encoding corruption (mojibake, NUL bytes), dropped human comments/flags, or unanchored prose rewrites.
- **Unverified completion claims:** reporting work as "fixed" or "passing" without running a command and showing output.
- **Cross-tool & cross-machine drift:** rule copies diverging across editors, CLIs, and multiple workstations.
- **Third-party skill risk:** copying community agent skills without scanning for prompt injection, credential harvesting, or shell exfiltration.

`agent-governance` enforces these boundaries through a compact contract (`v8.4.3`), deterministic Python validators, lifecycle hooks, and automated tests.

---

## Architecture

```mermaid
flowchart LR
    Sources["AGENTS.core.md + rules/10..70_*.md"] -->|"scripts/build_agents.py"| Built["AGENTS.built.md (<= 24 KB)"]
    Built -->|"scripts/deploy_LLM_contract.py"| AG["Antigravity: plugin rules + hooks + global validator + 12 skills"]
    Sources -->|"scripts/deploy_LLM_contract.py"| CC["Claude Code: ~/.claude/rules/*.md + CLAUDE.md + 12 skills"]
    Built -->|"scripts/deploy_LLM_contract.py"| CX["Codex: ~/.codex/AGENTS.md"]
    AG --> Projects["Work Repositories"]
    CC --> Projects
    Projects -->|"validate_pass.py"| QA["Post-edit diff, --check-project, --vet-skill, --check-upgrade"]
```

### Core Components
- **Modular Operating Contract (`AGENTS.core.md`, `rules/10..70_*.md`):** 8 source modules covering non-negotiable honesty/safety rules (`N1`–`N11`), execution planning, document/encoding safety, continuity artifacts, external-write gates (`X1`–`X6`), multi-agent/multi-machine workflow, and minimal-code defaults.
- **Size-Gated Compiler ([`scripts/build_agents.py`](scripts/build_agents.py)):** Strips frontmatter and operator-only blocks, computes a SHA-256 header, compiles [`AGENTS.built.md`](AGENTS.built.md), and fails if output exceeds host byte caps (`24,000` B for Antigravity, `32,768` B for Codex).
- **Cross-Tool Deployer ([`scripts/deploy_LLM_contract.py`](scripts/deploy_LLM_contract.py)):** Outward-only installer syncing `40` targets across Antigravity, Claude Code, and Codex with `--dry-run`, `--check`, `--doctor`, and retired-skill pruning.
- **Global Validator & Skill Security Gate ([`scripts/validate_pass.py`](scripts/validate_pass.py)):**
  - Post-edit diff checks for UTF-8 validity, NUL bytes, mojibake, dropped human `@me:` comments or `[DECISION NEEDED]` flags, and secret/`.env` leaks.
  - `--vet-skill <path>`: static + Python AST security scanner for stealth Unicode, prompt-injection overrides, credential harvesting, and exfiltration sinks.
  - `--init`, `--check-project`, `--inventory`, and `--check-upgrade <sha>`: standardized project scaffolding, whole-repo conformance auditing, and zero-loss upgrade proofs.
- **Lifecycle Hooks ([`hooks/`](hooks/)):**
  - `session_start.py` (`< 50 ms` continuity check): injects active project state, git status, active task board, and recent locked decisions/corrections at Turn 1.
  - `compaction_guard.py`: monitors live transcript growth and warns before context compaction drops active rules.
- **12 Canonical Engineering Skills ([`skills/`](skills/)):** Reusable workflows for architecture review (`/eng_review`), adversarial critique (`/steel_and_straw_men`), prompt sharpening (`/ambition_upgrade`), read-only multi-lens code audits (`/audit_code`), Red/Green TDD bug fixes (`/fix_code`), 1-ticket scoped delivery (`/build_slice`), project scaffolding/upgrades (`/create_project`, `/upgrade_project`), session handoffs (`/handoff`), forensic after-action reviews (`/aar`), UI design polish (`/ui_design`), and gated media extraction (`/ig_saved`).
- **Automated Tests & Adherence Traps ([`tests/`](tests/), [`traps/`](traps/)):** `40` `unittest` cases covering hooks, diff validation, skill vetting, project conformance, and upgrade parity, plus `15` behavioral adherence traps (`T1`–`T15`) designed to catch silent rule violations.

---

## Quick Verification (No Installation Required)

All scripts and tests run on **Python 3.8+ standard library only** (zero `pip` or `npm` dependencies):

```bash
git clone https://github.com/jjudge1901/agent-governance.git
cd agent-governance

# 1. Run all 40 unit tests
python -m unittest discover -s tests -v

# 2. Verify AGENTS.built.md matches sources and fits within the 24 KB host cap
python scripts/build_agents.py --check

# 3. Run the static + AST security scanner across all 12 skills
python scripts/validate_pass.py --vet-skill skills

# 4. Run whole-repo conformance validation on this repository itself
python scripts/validate_pass.py --check-project

# 5. Preview cross-tool installation targets without modifying local configs
python scripts/deploy_LLM_contract.py --dry-run
```

For full machine setup, installation, drift checks, and recovery commands, see [`SETUP.md`](SETUP.md) and [`reference/runbook.md`](reference/runbook.md).

---

## Repository Layout

| Path | Purpose |
|---|---|
| `AGENTS.core.md`, `rules/*.md` | Source-of-truth operating contract (`v8.4.3`) |
| `AGENTS.built.md` | Generated merged contract (`<= 24,000` B; never edited directly) |
| `scripts/` | Compiler (`build_agents.py`), cross-tool deployer (`deploy_LLM_contract.py`), validator (`validate_pass.py`), workspace scanner (`what_changed.py`) |
| `hooks/` | `SessionStart` and `PreInvocation` Python-stdlib lifecycle hooks |
| `skills/` | 12 canonical `SKILL.md` engineering workflows |
| `tests/` | 40 automated `unittest` cases |
| `traps/` | 15 behavioral adherence traps and damage fixtures (`T1`–`T15`) |
| `docs/` | Project specification, living task board, handoff log, and engineering reviews |
| `reference/` | Human-only revision history, runbook, platform notes, and historical snapshots |

---

## License

MIT License — see [`LICENSE`](LICENSE).
