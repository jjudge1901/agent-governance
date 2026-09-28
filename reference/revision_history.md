# Contract Revision History

Never loaded. The changelog v2.2 had as §5.4 and every version since dropped.
Each row records what changed **and which failure it answered** — a change with no
answering failure is a change nobody can evaluate.

| Version | Date | Change | Answering what |
|---|---|---|---|
| 2.2 | 2026-04 | Original framework. Rule Priority System, Completion Evidence Rule, Confidence Indicator, Assumption Tracking, Rollback Awareness, Document Change Protocol, Interaction IDs, Session/Artifact Index, Instruction System. 441 lines. | Initial governance |
| 2.3 | 2026-05 | Added Naming Validation Rule with hard `ABBREVIATIONS.md` dependency. | Naming drift on exports |
| 3.0 | 2026-05 | **Cut 68% (464 → 148 lines).** Added Workspace Integration, Anti-Hallucination Protocol, snake_case internal naming, Session Log, Backlog Protocol, richer Debugging Protocol. **Removed 28 sections**, including every self-reporting rule: Completion Evidence, Confidence, Assumption Tracking, Rollback Awareness, Document Change Protocol, rule weights, Interaction IDs, Artifact Index. | Ceremony was too heavy to follow |
| 4.0 | 2026-06 | Added Project Scaffold and Hooks Enforcement. Grew 3,382 chars over v3.0, of which **2,392 was operator documentation** about hook config paths. Introduced the line *"Agents do not need to remember these rules."* | Wanted mechanical enforcement |
| 5.0 | 2026-09 | Portability rewrite for Antigravity / Codex / Claude Code. Capability-neutral wording, precedence rule, N1–N8 non-negotiables. Fixed the v4.0 contradiction where `task.md` was both mandated and banned. Added `validate_pass.py`. | Six documented failures in one session: author-and-run `run.py`, `errors="ignore"`, prose replace breaking "Asana" 24×, false `[x]`, unevidenced "confirmed", self-answered `[DECISION NEEDED]` |
| 5.1 | 2026-09 | Restored from v2.x: rule weights, Completion Evidence Rule, Confidence, Assumption Tracking, Document Change Protocol, Rollback Awareness, R## response IDs, Artifact Index. | The v3.0 cut removed the self-reporting layer, which is the layer that failed |
| 6.0 | 2026-09 | Split into core + `rules/` + never-loaded `reference/`. Added `build_agents.py` with limit enforcement. N9 binds subagents; run defined; ask format; handoff protocol; prescription counter-rule. | Single file was 373 chars under Antigravity's 12,000 cap; operator docs were competing for attention with rules |
| 7.0 | 2026-09 | Core cut to the honesty layer only; most rules now conditional. N10 (read completely), N11 (announce irreversible). New `50_external.md` for connector writes. Comment protocol (`@me:` / `@agent`). Corrections log. Script reuse rules. Naming mirrors the export convention. Artifact header + per-artifact revision history. `install.py`, trap suite, this file. | Always-on load was 15,488 of 17,739 chars — the split had not actually reduced what loads. Plus: no reading rules, corrections evaporating, external writes uncovered, script sprawl, no way to measure adherence |
| 7.1 | 2026-09-01 | Internal naming becomes `project_topic_type.md` — underscore between fields, hyphen inside them, type from a fixed eleven-word vocabulary. Version and status dropped from filenames; they live in frontmatter, the artifact index, and git. Export naming unchanged. Frontmatter keys realigned to the new scheme. | Abbreviated names were long, `topic_type` was not descriptive, and `v01`/`Drft` in a filename duplicated facts that git and the frontmatter already hold — the same duplication the Document Change Protocol tells agents to check for |
| 7.2 | 2026-09-01 | Antigravity install changed from copying files into `.agent/rules/` to a managed block inside `~/.gemini/GEMINI.md` (rule spine + pointers, ~440 tokens), preserving all existing content. `install.py --doctor` added. `WORKSPACE_GUIDELINES.md` folded into `40_workspace.md` (system folders, workspace-root framing) and `reference/runbook.md` (the human-facing prompt advice), then retired. `SETUP.md` added. | Empirical: six rule files installed to `~/.gemini/.agent/rules/` produced `Rules (1)` in Antigravity's panel — that path is not read globally. Also: no way to tell whether a second machine matched this one, and two governance documents were ~90% duplicated with machine-specific absolute paths |
| 7.3 | 2026-09-28 | Severity and proportionality. `AGENTS.core.md` §0 now states that CRITICAL is reserved for rules preventing damage that cannot be seen afterwards, and that process, bookkeeping and continuity rules are REQUIRED. Six sections relabelled CRITICAL → REQUIRED: `10_execution.md` §3, `20_documents.md` §3, `30_artifacts.md` §5 and §6, `40_workspace.md` §4, and `50_external.md` §1 (a rationale section, now carrying no weight). A **Proportionality** clause added to §0: ceremony scales with blast radius and reversibility, and never waives §1 or any CRITICAL rule. Rule text otherwise unchanged. | Measured, 2026-09-16: a routine drafting pass took 8m09s for 3 changes, and a 13-day session had silently dropped the protective rules — no commit since 2026-09-03, `validate_pass.py` never run, no revision history on the artifact — while still paying for the visible ones (re-reads, single edits, backup copies). With 13 of 28 sections marked CRITICAL, the contract gave no signal about what to sacrifice under pressure, so the agent sacrificed the wrong things. Detail in `docs/governance_edit-latency_review.md` |

## Open decisions

- **Internal naming** — RESOLVED in v7.1. `project_topic_type.md` agrees with
  `ABBREVIATIONS.md` §2 (snake_case internal, abbreviations for export), so the
  contradiction is gone and no amendment to that file is needed.
- **`ABBREVIATIONS.md` §13** requires a "Document Change Protocol" that did not
  exist between v3.0 and v5.1. Restored in v5.1; the cross-reference is now valid.
- **`ABBREVIATIONS.md` §15** names `WORKFLOWS.md` and `TEMPLATES.md` as system
  dependencies. Neither exists.
- **No baseline trap score.** v4.0 and v7.0 have not been scored against the same
  suite, so the claim that v7.2 is better than v4.0 is untested.
