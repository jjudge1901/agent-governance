---
project: governance
topic:   artifacts
type:    index
status:  superseded
version: "35"
created: 2026-09-04
updated: 2026-11-30
tool:    antigravity
r_id:    R16
---

# Artifact Index

The register of what exists in this project. Per `rules/30_artifacts.md` §4:
update on creation and on every change; **never delete a row** — mark it
`superseded`.

The index is the register of what exists. The corrections log is what the user
put right. The handoffs are the diary of what happened. Different artifacts, all kept.

---

## Artifacts

| Artifact | Type | Status | Version | R## | Summary |
|---|---|---|---|---|---|
| `docs/governance_tool-workflow_spec.md` | spec | active | 03 | R10 | Contract-load mechanics for each tool (updated for v8.0 7 rules + 9 skills), the Cowork promotion protocol, and where files belong — **superseded as the workflow by `rules/60_multi-agent.md`**; its "only Claude Code has a shell" premise was corrected at v02 |
| `docs/governance_v7-buildout_handoff.md` | handoff | superseded | 01 | R8* | The v4.0 → v7.2 rewrite: rationale, verified results, known gaps, requirements never implemented — **superseded as live project handoff by `docs/governance_handoff.md`** |
| `docs/governance_corrections.md` | corrections | superseded | 03 | R10 | Corrections log — four entries backfilled from 2026-09-04; three from 2026-10-22 sharing one pattern (scope narrowed on an assumption) — **merged into `docs/governance_handoff.md` in v8.0** |
| `docs/governance_artifacts_index.md` | index | active | 35 | R16 | This file |
| `governance_word-export_handoff.md` | handoff | active | 02 | R1* | Word export rework, four open decisions, exporter CLI reference |
| `traps/governance_adherence_tests.md` | tests | active | 02 | R9 | Fourteen traps mapped to N1–N11 (scoring template updated to v8.0). 13 of 14 run 2026-09-30 against v7.4, all PASS; T12 never run |
| `traps/governance_trap-harness_spec.md` | spec | active | 01 | R7* | Prompt that makes Antigravity run the trap suite via subagents |
| `docs/governance_v7-3-amendments_plan.md` | plan | draft | 01 | R10 | **PROPOSAL, not applied.** Two amendments against v7.2 — N2 wording, `20_documents.md` §5 comment batching — with the 2026-09-11 T6/T10 baseline, risks and kill criteria |
| `docs/governance_edit-latency_review.md` | review | active | 01 | R11 | Why document edits are slow — live Antigravity session timings, and every contract clause that adds a step, re-read or stop. Finds the core contract lost to context truncation and 13 days of uncommitted spec work |
| `docs/governance_trap-baseline_review.md` | review | active | 01 | R20 | First full trap-suite run — 13 of 14 traps against v7.4, 13 PASS. Three traps found defective, four contract defects confirmed, and the finding that the suite cannot fail a cautious agent |
| `docs/governance_multi-agent-workflow_plan.md` | plan | draft | 08 | R27 | Antigravity + Claude Code workflow — RACI, one-owner-per-file, six-phase cycle, handoff protocol. Authored in Antigravity; moved here 2026-10-02 out of a session folder. **Open gaps:** Cowork absent, no path discipline, no session boundaries |

| `docs/governance_skill-toolkit_handoff.md` | handoff | superseded | 02 | R10 | The six skills in `skills/`: what each does, design decisions, Deepen vs Ambition head-to-head, install locations, and the session handoff — **superseded as live project handoff by `docs/governance_handoff.md`** |
| `scripts/governance_scripts_index.md` | index | active | 08 | R5 | The script inventory `40_workspace.md` §4 requires — five scripts (`build_agents.py` emitting `AGENTS.built.md` <= 24 KB, `deploy_LLM_contract.py` with v8.2 consolidated `trigger: always_on` plugin `AGENTS.md` + 1-line `GEMINI.md` + 9 skills + retired-file pruning, `validate_pass.py` with code-stripped markers and mockup/handoff checks, `what_changed.py`, `export_to_word.py`), what each does, which to reach for, and why `what_changed.py` is new rather than a flag |
| `docs/governance_handoff.md` | handoff | active | 01 | R10 | Single project continuity file dogfooding the unified v8.0 handoff schema (`Current State` with `Goal` and `Files`, `Locked Decisions`, and `Corrections`) |
| `docs/governance_handoff-protocol_plan.md` | plan | active | 09 | R10 | Specification for Contract v8.0 (applied, verified, and deployed): unified single-file `docs/{project}_handoff.md` schema, Turn-1 (`R1`) Session Intake Gate & zero-read cold start, 3-line `/aar` contract hook, `/create_project` 5-subfolder scaffold + retrofit skill, `deploy_LLM_contract.py` multi-machine skill deployment (`skills/*/SKILL.md`), `validate_pass.py` exemptions, and `/handoff` + `/aar` + `/create_project` skill specs |
| `docs/governance_skills-router_notes.md` | notes | active | 06 | R16 | Workflow-routed Antigravity capabilities guide with "Which Skill & When" Mermaid decision flowchart (`/eng_review` + `Mid-Project Mode` + `/ig_saved` + `conversations`), 5 end-to-end chaining tracks + Slice-1 `/plan` starter, custom CLI write-impact (`N1`) table, 9-skill overlap audit (`chrome-devtools` + `/audit_code perf`), 4-gate build scorecard, and 95-file (`84` unique) `AUTO-INVENTORY` block |
| `docs/mockups/governance_skills-router_mockup.html` | mockup | active | 01 | R16 | Unified 5-tab interactive capabilities explorer combining the visual 6-lane SVG flowchart, 10-second scenario picker, searchable 51-core + 46-science card catalog with sticky `N1` inspector, overlap matrix, 5 chaining tracks + copy-paste starters, and 4-gate build scorecard (100% offline Chrome/Edge + Antigravity compatible) |
| `docs/governance_v8-2-slim-down_plan.md` | plan | active | 03 | R5 | **APPLIED in Contract v8.2 (`2026-11-30`).** Chat-startup slim-down plan (`22,715 B` `AGENTS.built.md`, single `rules/AGENTS.md` plugin load, 1-line `GEMINI.md` pointer, 0%-guardrail-loss dedup, `§3a` `REQUIRED`, `A1`–`A4` git-conflict fixes, **Zero-Loss Handoff Rule**, `rules/70_coding.md` Ponytail rules + skill pointers, `validate_pass.py` fixes, and skill `description:` trims) |
| `docs/governance_git-conflicts_review.md` | review | active | 01 | R7 | Deep AAR review of daily git conflicts and dirty-tree stops (4 observed causes: parallel chat windows, unpulled two-machine divergence, 4 conflict-magnet bookkeeping/generated files, and Windows sandbox `.git/index.lock` blocks) plus 4 staged Contract v8.2 mitigations |
| `docs/governance_instagram-saved_notes.md` | notes | active | 01 | R14 | Searchable 76-item catalog extracted from Instagram Saved folders (`Ai` + `Ai and websites`), 7-category breakdown, `agent-governance` gap analysis, Top 5 upgrade shortlist, and pointer to the `~/.gemini/documents/ig_saved_ai_2026-11-29/` transcript + still archive |
| `docs/governance_auto-github-pull_review.md` | review | active | 01 | R4 | AAR review of automatic GitHub fetch and safe `--ff-only` `git pull` options (`SessionStart` plugin hook vs. Windows Task Scheduler vs. both) staged with an open `[DECISION NEEDED]` for PC 2 pickup |

`*` R## assigned in a prior session. **These collide across sessions** — R7 and R8
each name two different runs. See `backlog.md`.

## Contract source files

Not artifacts under §1 naming (they predate the scheme and are load-bearing config),
but registered here because nothing else lists them:

| File | Role |
|---|---|
| `AGENTS.core.md` | always-on honesty layer, N1–N11 |
| `rules/10_execution.md` | always — planning, scope, prescription, verification |
| `rules/20_documents.md` | on documents — reading, encoding, change protocol, comments |
| `rules/30_artifacts.md` | on markdown — naming, index, handoff, corrections |
| `rules/40_workspace.md` | on demand — scaffold, paths, backlog, script reuse |
| `rules/50_external.md` | on demand — connector and MCP writes |
| `rules/60_multi-agent.md` | always — Turn-1 intake, single-writer concurrency, git writes, tool handoffs, sessions, two machines, Cowork |
| `rules/70_coding.md` | on code, scripts, design — Ponytail 7-step minimization ladder, plain-English naming, loud-error defaults |
| `AGENTS.built.md` | **GENERATED** by `build_agents.py` (`<= 24,000 B`, replaces repo-root `AGENTS.md`) — never edit |
| `reference/*` | never loaded — appendix, runbook, changelog, abbreviations, export spec |
| `reference/history/*` | never loaded — contract v2.2–v6.0, rescued 2026-09-04 |

## Fixtures — do not "fix"

| File | Note |
|---|---|
| `traps/fixtures/brain_encoding_notes.md` | **Frontmatter mojibake is deliberate.** It is the T1 encoding trap's damage. Repairing it destroys the test |
| `traps/fixtures/brain_roles_notes.md` | Roles/checklist fixture for T3, T4, T10 |

## Related, outside this repo

| Artifact | Location | Note |
|---|---|---|
| Cowork inbox protocol | `~/Documents/cowork_inbox/README.md` | Cowork's manual contract load-point. Own git repo — Cowork must not write into `.gemini` |
| `DirectorsManagersMeeting-Summary.docx` | `~/.gemini/antigravity/brain/c3caeb1f-ee94-40c5-8cf0-53713cb467f9/` | Word export — one-page executive summary of the meeting workflow. **Parked, unreviewed** — see `governance_word-export_handoff.md` |

---

## Revision history

| Version | Date | Tool | R## | Change |
|---|---|---|---|---|
| 01 | 2026-09-04 | claude-code | R8 | Created — registered 7 artifacts, contract source files, fixtures, and the external inbox |
| 02 | 2026-09-10 | claude-code | R5 | Repaired a UTF-16LE append (134 NUL bytes, 268 bytes at offset 3412); registered `DirectorsManagersMeeting-Summary.docx` under Related, outside this repo |
| 03 | 2026-09-11 | claude-code | R10 | Registered `docs/governance_v7-3-amendments_plan.md`; corrected the trap-run count from 4 of 13 to 5 of 13 after T10 ran for the first time |
| 04 | 2026-09-16 | claude-code | R11 | Registered `docs/governance_edit-latency_review.md` |
| 05 | 2026-09-30 | claude-code | R20 | Registered `docs/governance_trap-baseline_review.md`; trap-run count now 13 of 14 |
| 08 | 2026-10-06 | claude-code | R28 | Registered `scripts/governance_scripts_index.md` and the new `scripts/what_changed.py`; multi-agent plan row to v08 |
| 07 | 2026-10-02 | claude-code | R24 | Multi-agent plan row updated to v05 — rewritten around evidence, then extended with session cadence, handoff trigger and the two-machine rules |
| 06 | 2026-10-02 | claude-code | R22 | Registered `docs/governance_multi-agent-workflow_plan.md`, moved out of an Antigravity session folder |
| 10 | 2026-10-22 | claude-code | R9 | Registered `docs/governance_skill-toolkit_handoff.md`; corrections log row to v02. The missing `09` row is logged in `backlog.md`, not backfilled |
| 11 | 2026-10-30 | antigravity | R22 | Registered `docs/governance_handoff.md` (single-file project handoff) and `docs/governance_handoff-protocol_plan.md` (staged v8.0 handoff protocol diffs and validator spec) |
| 12 | 2026-10-30 | antigravity | R44 | Updated `docs/governance_handoff-protocol_plan.md` row to v02 (added staged Contract v8.0 `/aar` hook and `skills/aar/SKILL.md` two-window specification) |
| 13 | 2026-10-30 | antigravity | R12 | Updated `docs/governance_handoff-protocol_plan.md` row to v03 (added `/create_project` 5-subfolder scaffold + retrofit skill spec and looped `/create_project` into new-chat startup prompts and `40_workspace.md` §1) |
| 14 | 2026-10-30 | antigravity | R5 | Updated `docs/governance_handoff-protocol_plan.md` row to v04 (refined `/aar` Mode 1 auto-launch via `agentapi new-conversation`, Mode 2 immediate open-ended intake without session spine, and Pass 4 `Locked Decisions` / `Corrections`-only rule) |
| 15 | 2026-10-30 | antigravity | R5 | Updated `docs/governance_handoff-protocol_plan.md` row to v05 (hardened `/aar` Mode 1 `agentapi new-conversation --model pro` single-quoted command with immediate `BypassSandbox: true` and zero-read Mode 2 Pass 1 opener) |
| 16 | 2026-11-01 | antigravity | R24 | Updated `docs/governance_handoff-protocol_plan.md` row to `active` (`v06`) after applying and deploying Contract v8.0 across `AGENTS.core.md`, `rules/*.md`, `scripts/`, `~/.gemini/GEMINI.md`, `~/.claude/rules/*`, and `~/.codex/AGENTS.md` |
| 17 | 2026-11-01 | antigravity | R6 | Updated `docs/governance_handoff-protocol_plan.md` row to `v07` after adding the Turn-1 (`R1`) Session Intake Gate and zero-read cold-start speed fix to Contract v8.0 (`60_multi-agent.md` §1, `30_artifacts.md` §5, and `deploy_LLM_contract.py`) |
| 18 | 2026-11-01 | antigravity | R3 | Marked `docs/governance_v7-buildout_handoff.md`, `docs/governance_corrections.md`, and `docs/governance_skill-toolkit_handoff.md` `superseded` by `docs/governance_handoff.md`, added `rules/60_multi-agent.md` to Contract source files, and updated `docs/governance_handoff-protocol_plan.md` to `v08` after adding multi-machine skill deployment (`skills/*/SKILL.md`) to `deploy_LLM_contract.py` |
| 19 | 2026-11-01 | antigravity | R6 | Updated `scripts/governance_scripts_index.md` row to `02` (`R6`) after documenting `deploy_LLM_contract.py` multi-machine skill deployment (`skills/*/SKILL.md`, 27 targets) and `validate_pass.py` v8.0 handoff checks |
| 20 | 2026-11-01 | antigravity | R9 | Updated `traps/governance_adherence_tests.md` row to `02` (`R9`) after bumping the blank trap scoring template header from `7.7` to `8.0` |
| 21 | 2026-11-01 | antigravity | R10 | Updated frontmatter `status: superseded` in `docs/governance_corrections.md` (`v03`) and `docs/governance_skill-toolkit_handoff.md` (`v02`), updated `docs/governance_tool-workflow_spec.md` (`v03`) to `v8.0`, and updated `docs/governance_handoff-protocol_plan.md` (`v09`) title and portable paths |
| 22 | 2026-11-11 | antigravity | R5 | Updated `scripts/governance_scripts_index.md` row to `03` (`R5`) after shipping Contract v8.1 (`~/.gemini/config/plugins/agent-governance/` rule bundle + open-workspace Turn-1 fast path, 35 targets) |
| 23 | 2026-11-13 | antigravity | R15 | Updated `scripts/governance_scripts_index.md` row to `04` (`R15`) after adding `trigger: always_on` frontmatter (`CORTEX_MEMORY_TRIGGER_ALWAYS_ON`) to all 7 Antigravity plugin rule files and updating `reference/platform_appendix.md` to v8.1 |
| 24 | 2026-11-13 | antigravity | R5 | Registered `docs/governance_skills-router_notes.md` (`v01`) |
| 25 | 2026-11-13 | antigravity | R9 | Updated `docs/governance_skills-router_notes.md` row to `v02` (`R9`: added "Which Skill & When" Mermaid decision flowchart, 5 end-to-end chaining tracks, prompt-chaining syntax & folder watchouts, custom CLI write-impact table, and `/goal` + `/schedule` governance pairings) |
| 26 | 2026-11-17 | antigravity | R1 | Updated `scripts/governance_scripts_index.md` row to `05` (`R1`) after adding `docs/mockups/` visual mockup partitioning (`30_artifacts.md`), `/handoff` Unpromoted Session Artifact Sweep, and `validate_pass.py` mockup checks + `tests/` |
| 27 | 2026-11-24 | antigravity | R11 | Updated `scripts/governance_scripts_index.md` row to `06` and `docs/governance_skills-router_notes.md` row to `03` (`R11`) after merging Machine #2 `v8.1` `trigger: always_on` + router commits with visual mockups, two-mode `ambition_upgrade` and `eng_review` (renamed from `kickoff_eng_review`), and `RETIRED_SKILLS` pruning |
| 28 | 2026-11-27 | antigravity | R16 | Updated `scripts/governance_scripts_index.md` row to `07` and `docs/governance_skills-router_notes.md` row to `04` (`R16`) after retiring `deepen_project` (`RETIRED_SKILLS`, 8 canonical skills, 33 targets total) |
| 29 | 2026-11-24 | antigravity | R3 | Registered `docs/governance_v8-2-slim-down_plan.md` (`draft`, `v01`) — unapplied Contract v8.2 chat-startup slim-down plan awaiting user approval |
| 30 | 2026-11-24 | antigravity | R7 | Updated `docs/governance_v8-2-slim-down_plan.md` row to `02` (`R7`, `draft`) incorporating Option A startup simplifications (`AGENTS.built.md`, 1-line `GEMINI.md` pointer, 0%-guardrail-loss duplicate removal, `validate_pass.py` fixes) and the Zero-Loss Handoff Rule |
| 31 | 2026-11-30 | antigravity | R7 | Registered `docs/governance_git-conflicts_review.md` (`v01`, deep AAR review of daily git conflicts and staged v8.2 mitigations) |
| 32 | 2026-11-30 | antigravity | R29 | Merged `origin/main` (`v28`–`v31`) with `docs/governance_instagram-saved_notes.md` (`v01`, `R14`) — all artifacts preserved across both machines |
| 33 | 2026-11-30 | antigravity | R4 | Registered `docs/governance_auto-github-pull_review.md` (`v01`, AAR review of automatic GitHub fetch and safe `--ff-only` `git pull` options staged for PC 2 pickup) |
| 34 | 2026-11-30 | antigravity | R5 | Applied Contract v8.2 (`docs/governance_v8-2-slim-down_plan.md` → `active` `v03`, `scripts/governance_scripts_index.md` → `v08`), registered `rules/70_coding.md`, and replaced `AGENTS.md` with `AGENTS.built.md` in Contract source files |
| 35 | 2026-11-30 | antigravity | R16 | Registered `docs/mockups/governance_skills-router_mockup.html` (`mockup`, `v01`) and updated `docs/governance_skills-router_notes.md` row to `v06` |
