---
project: governance
topic:   matt-pocock-workflow
type:    tasks
status:  active
version: "01"
created: 2026-12-05
updated: 2026-12-06
tool:    antigravity
r_id:    R7
spec:    docs/governance_matt-pocock-workflow_plan.md
asana:   unlinked
---

# governance — Living Ticket Board

## Original Spec Tickets (T1–T8)
- [x] (`c93e49f`) **T1 · Contract v8.3 output rules** — BLUF, Minto Pyramid, 80% ASD-STE100 + plain high-school English, 1-line `R##` footer.
- [x] (`56b8864`) **T2 · Contract v8.4 rule streamlining** — `N1`–`N11` → 8 walls, `S1`/`S4`, YAML headers kept, Option 2+ continuity & ticket board rules.
- [x] (`cbeff54`) **T3 · `#4` Python-stdlib hooks & Option 2+ skills** — `SessionStart` + `PreInvocation` compaction guard hooks, `tests/test_hooks.py`, and `/handoff` + `/aar` updates (live `SessionStart` verified on Turn 1).
- [x] **T4 · Dogfood `docs/governance_tasks.md`** — Create this board, link from `governance_handoff.md` and `governance_matt-pocock-workflow_plan.md`, and verify `SessionStart` injects it. *Done when: `validate_pass.py` 0 FAIL/0 WARN, `session_start.py` injects this board, and committed.*
- [x] **T5 · Run A skill upgrades** — Upgrade `audit_code` (Martin Fowler 10 smells), `ambition_upgrade` (`grill` mode), and `eng_review` (Facts vs. Decisions, Prototype-before-Spec, `*_tasks.md` generation). *Done when: all 3 skills updated, `deploy_LLM_contract.py --check` green, `validate_pass.py` 0 FAIL/0 WARN.*
- [x] **T6 · Run B `/build_slice` & router update** — Ship manual-only `/build_slice` (1 ticket/chat + 2-axis fresh-context review), wire `handoff`, and update `docs/governance_skills-router_notes.md` + `docs/mockups/governance_skills-router_mockup.html`. *Done when: `/build_slice` deployed, router notes + HTML updated, `validate_pass.py` + `deploy_LLM_contract.py --check` green.*
- [ ] **T7 · [PARKED · 2026-12-06] Connect Asana MCP to Antigravity** — Held off / backlogged per R8 decision (Asana MCP is not connected in Claude Code, and official V2 OAuth requires pre-registered MCP App + `npx`). Revisit later under Parked Ideas.
- [ ] **T8 · Startup speed audit & 2-week freeze** — Measure chat startup impact of the 60 science plugin skills and other installed plugins, then start a 2-week `agent-governance` edit freeze. *Done when: timing baseline recorded and plugin decisions made.*

## Approved Mid-Build Additions (A#)
- [x] **A1 [ADDED · 2026-12-06] · Contract v8.4.1 full-repo alignment & mandatory audit rule** — Codify full-repo audit on contract updates and align all skills, rules, scripts, traps, and docs (`build_agents.py --check`, `deploy_LLM_contract.py --check` 35/35 OK, `validate_pass.py` 0 FAIL/0 WARN).

## Parked Ideas
- [2026-12-05] Build `/wayfinder` navigation skill (deferred until after 2-week freeze).
- [2026-12-05] Run full token-budget audit across skills and rules (deferred until after 2-week freeze).
- [2026-12-05] Build unified UI & UX design + audit skill (Candidate #4, paired with `generative_ui` + `Taste` + WCAG/ship checks).
- [2026-12-05] Revisit custom `/branch` two-window chat-branching skill if native Antigravity branching falls short.
- [2026-12-06] Revisit Asana integration (`T7`): choose between a Python-stdlib PAT sync script (work-PC safe per `R39`), official V2 OAuth MCP via `npx mcp-remote` (personal PC), or browser fallback.
- [2026-12-06] Rename "ticket" wording to "task" across contract rules (`AGENTS.core.md`, `rules/30_artifacts.md`), skills (`build_slice`, `handoff`, `eng_review`), hooks, tests, and active docs (board filename `*_tasks.md` and `T#` IDs already match).
