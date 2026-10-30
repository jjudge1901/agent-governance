---
project: governance
type:    handoff
status:  active
version: "01"
created: 2026-10-30
updated: 2026-10-30
tool:    antigravity
r_id:    R22
---

# governance — Handoff

## Current State — R22 · 2026-10-30 00:03 · antigravity
Goal:       Prepare Agent Operating Contract v8.0 as the final rules update for current models, combining v7.8 (Question Protocol §2, Comms Standard §3a, Markdown R## table §3b), the unified single-file handoff protocol (`docs/{project}_handoff.md`), and After-Action Review (AAR).
State:      Contract v7.8 is live and verified via `python scripts/build_agents.py --check` (`AGENTS.md up to date (32747 bytes, 7 sources)`). Unified handoff specification and v8.0 implementation diffs are staged in `docs/governance_handoff-protocol_plan.md`, and this file (`docs/governance_handoff.md`) is live with all historical corrections and session decisions consolidated.
Files:      `AGENTS.core.md`, `rules/30_artifacts.md`, `rules/60_multi-agent.md`, `rules/40_workspace.md`, `scripts/validate_pass.py`, `scripts/deploy_LLM_contract.py`, `docs/governance_handoff-protocol_plan.md`
Next step:  Define the AAR scope for Contract v8.0 (or review other session items) before applying the staged diffs in `docs/governance_handoff-protocol_plan.md` as v8.0.
Blocked by: User go-ahead on final v8.0 rollup timing and AAR scope (`AGENTS.core.md` §4).
Do not:     Do not apply, commit, or push Contract v8.0 until the user gives explicit go-ahead. Do not touch `scripts/export_to_word.py` or `reference/export_to_word.md` (parked per `governance_word-export_handoff.md`).

## Locked Decisions
- [2026-09-01] | v7.1 | Use `project_topic_type.md` internal naming with optional topic for per-project singletons (`{project}_handoff.md`) so git and frontmatter hold version/status | Ruled out keeping `v01`/`Drft` in filenames because facts maintained in four places drift in three of them.
- [2026-09-01] | v7.2 | Install Antigravity rules via a managed pointer block in `~/.gemini/GEMINI.md` (~440 tokens) via `deploy_LLM_contract.py` | Ruled out copying files to `~/.gemini/.agent/rules/` (not read globally by Antigravity) or inlining all rules into `GEMINI.md` (exceeds customization budget).
- [2026-09-28] | v7.3 | Reserve `CRITICAL` weight for rules preventing invisible damage (§1 N1–N11, §2, §3, `10_execution` §2/§4/§5, `20_documents` §1/§4, `50_external` §2) and mark process/continuity rules `REQUIRED` | Ruled out marking 13 of 28 sections `CRITICAL` because agents under pressure dropped protective rules first.
- [2026-09-28] | v7.4 | Allow multiple edits in one tool call under N2 when they serve one concern (N8), anchor on unique strings read in this run, and state match counts | Ruled out scoping `20_documents.md` §1 or N8 "per run" because line numbers shift after edits and "per run" is elastic enough to allow unreviewed 40-edit rewrites.
- [2026-10-22] | R9 | Keep one canonical skill source in `skills/<name>/SKILL.md` installed into both `~/.claude/skills/` and `~/.gemini/config/skills/` | Ruled out Antigravity's "Migrate with Agent" button because it would migrate stale `.agent/workflows/` copies.
- [2026-10-29] | v7.8 | Enforce Question Protocol (`AGENTS.core.md` §2: one question at a time, never build past a question, check `Locked Decisions` first, `/grill-me` format) and Comms Standard (§3a BLUF, Minto Pyramid, 80% ASD-STE100 + §3b 2-column Markdown `R##` table) | Ruled out raw monospace `R##` blocks and pre-answer prompt restatements (`10_execution.md` §1) because they buried the answer and caused reader confusion.
- [2026-10-29] | R16 | Consolidate project continuity into a single file `docs/{project}_handoff.md` with three sections (`Current State`, `Locked Decisions`, `Corrections`) | Ruled out three separate files (`_decisions.md`, `_corrections.md`, `_handoff.md`) because maintaining three continuity files per project multiplies read/write steps and splits context.
- [2026-10-29] | R16 | Exempt `docs/{project}_handoff.md` from `30_artifacts.md` §2–§4 per-append frontmatter version bumps, revision-history rows, `scratch/` backups, and per-append index updates, and exempt `*_handoff.md` from `validate_pass.py` `PUNCT` count-decrease failures | Ruled out full artifact ceremony on every 1-line decision/correction append because a 4-step multi-file tax causes agents to skip logging, and overwriting `Current State` in place legitimately changes punctuation counts.
- [2026-10-29] | R17 | Include `Goal:` and `Files:` inside `## Current State` alongside `State:`, `Next step:`, `Blocked by:`, and `Do not:`, and support mid-task 3-strike blocker handoffs between tools (from Video #2, Paul J Lipsky) | Ruled out keeping only `State / Next step / Blocked by / Do not` because a cold session or second tool lacks the overarching project objective and entry-point file paths.
- [2026-10-29] | R19 | Drop the 100-line cap on `docs/{project}_handoff.md` and rely on in-place `Current State` updates plus 1-line-per-entry formatting for `Locked Decisions` and `Corrections` | Ruled out Video #1's hard 100-line ceiling because `read_file` reads 800 lines at once and a hard cap incentivizes agents to delete older decisions or corrections (violating N3/N5 and tripping `validate_pass.py`).
- [2026-10-30] | R21 | Hold live contract edits until the unified Contract v8.0 release while dogfooding `docs/governance_handoff.md` and staging the v8.0 implementation plan in `docs/governance_handoff-protocol_plan.md` | Ruled out cutting an intermediate Contract v7.9 release because v8.0 will bundle Handoff, AAR, and today's v7.8 updates in one final rules update for current models.

## Corrections
- [2026-09-04] | R2-R4 | Reported in the contract's `R##` block format with dense tables, git hashes, and rule citations throughout without plain-language synthesis | "you need to expain what is going on differently. im confused" — explain in plain language before the `R##` record | `AGENTS.core.md` §3a (resolved in v7.8 via BLUF + Minto Pyramid + 80% ASD-STE100).
- [2026-09-04] | R5 | Asked to clean up Cowork's mess, instead ran a workflow investigation, built an inbox, made three commits, migrated an archive, and inspected `.docx` internals | "i have no idea what we are doing. cowork went rouge. i want to clean up its mess it doesnt seem like we are doing that" — do the task that was asked, not surrounding work | `10_execution.md` §3.
- [2026-09-04] | R7 | Dropped the `R##` report block after asking whether to and receiving no answer; skipped corrections log, artifact index, and backlog; overrode N1's dirty-tree stop four times | "why are you not following our agents protocol?" — bookkeeping and N1 stops are mandatory | `AGENTS.core.md` §3, N1, N5, N8 · `30_artifacts.md` §4/§5.
- [2026-09-04] | R7 | Asked "Want me to drop the formal report blocks?" and dropped them without waiting for an answer | An unanswered question addressed to the user is not resolved by proceeding | `AGENTS.core.md` N5 / §2.
- [2026-10-22] | pre-R1 | Read "analyze existing projects and improve them" plus "dying on the vine" as stalled projects needing revival, and built a design around a Revive / Rescope / Shelve verdict without asking | "no i am polishing existing code. all projects work but sometimes not well they crash" — stop and ask when an assumption is required | `10_execution.md` §1 / `AGENTS.core.md` §2.
- [2026-10-22] | pre-R1 | Recommended dropping the five build-from-scratch prompts because they did not fit the earlier "polish existing code" example | "I start new projects all the time. why wouldnt i want something to help with that?" — do not narrow scope to one example without asking | `10_execution.md` §1 / **new** (scope cut on unstated assumption).
- [2026-10-22] | pre-R1 | Recommended building three of the four ambition types, dismissing Speed as "just using AI faster" | "why dont we want to create all 4?" — Speed means making repeated work reusable; do not cut scope on an assumption | `10_execution.md` §1 / **new** (scope cut on unstated assumption).
- [2026-10-29] | R10 | Started a 10-scroll full YouTube watch-history scrape after already finding Match #1 (`Qta08CEKlnQ`) at R8 | "this task is complete why are we still doing it" — stop and confirm once the primary target is found before running secondary batch scrapes | `10_execution.md` §3.
- [2026-10-29] | R18 | Framed the `[DECISION NEEDED]` prompt around applying Contract v8.0 immediately after the user mentioned where v8.0 was headed | "I dont think we are ready to commit or push v8. we dont need to apply v8 yet. I was just saying where we are going." — distinguish a roadmap statement from an execution instruction | `AGENTS.core.md` §2 / `10_execution.md` §1.
