---
project: governance
topic:   scripts
type:    index
status:  active
version: "07"
created: 2026-10-06
updated: 2026-11-27
tool:    antigravity
r_id:    R16
---

# Scripts Index

The inventory `rules/40_workspace.md` §4 requires. **Read this before writing any
script.** If one here does the job, or does it with a flag, extend that one instead —
extending is a Revise under the Document Change Protocol. A new script is justified
only when nothing here fits, and the run report must say which were checked and why.

No script may modify a source document (N2). Every script below is read-only with
respect to documents: they generate, copy, or report.

| Script | Does | Writes | Created |
|---|---|---|---|
| `build_agents.py` | Merges `AGENTS.core.md` + `rules/*.md` into the single `AGENTS.md` Codex reads. Strips `<!-- operator-only -->` sections. Enforces Antigravity's 12,000-char per-file limit and Codex's 32,768-byte total | `AGENTS.md` | pre-R20 |
| `deploy_LLM_contract.py` | Copies the contract and all 8 canonical skills (`skills/*/SKILL.md`) out to each tool's own location — `~/.claude/rules/` + `~/.claude/skills/` for Claude Code, a managed block in `~/.gemini/GEMINI.md` + local plugin rules bundle (`~/.gemini/config/plugins/agent-governance/` with `trigger: always_on` frontmatter) + `~/.gemini/config/skills/` for Antigravity, `AGENTS.md` for Codex (33 targets total) — and prunes `RETIRED_SKILLS` (`kickoff_eng_review`, `deepen_project`) from installed skill directories. Copies outward only, never reads back. `--check` detects drift and retired leftovers, `--doctor` reports machine state | installed copies | pre-R20, renamed from `install.py` at R22; skills added at R3 (v8.0); Antigravity plugin rules bundle added at R5/R15 (v8.1); `RETIRED_SKILLS` pruning added at R5/R16 |
| `validate_pass.py` | Post-pass damage check on changed documents and visual mockups: encoding, NUL bytes, mojibake, lost punctuation (`*_handoff.md` and `.html`/`.svg` mockups exempt; checks 9-key handoff schema and `docs/mockups/{project}_{topic}_mockup.<html|svg|png>` naming + PNG header), dropped `[TODO]` / `[DECISION NEEDED]`, deleted `@me:` comments, checklist items flipped to `[x]`, claims without evidence | nothing | pre-R20; v8.0 handoff check added at R24; mockup check added at R1 |
| `what_changed.py` | One report of what moved across the whole workspace — uncommitted changes, unpushed commits, which tool committed last, and folders that are not git repositories at all. Answers "what did I leave behind" before switching machines | nothing | R28 |
| `export_to_word.py` | Markdown to `.docx` export. **Parked and unreviewed** — see `governance_word-export_handoff.md`. Untracked by deliberate choice; not part of the contract tooling | `.docx` files | pre-R20, parked |

## Which to reach for

- **Changed a rule?** `build_agents.py`, then `deploy_LLM_contract.py`, then
  `deploy_LLM_contract.py --check`. That is rule 5a in `rules/60_multi-agent.md` —
  a rule change is not live until `--check` says every copy matches.
- **Changed a document?** `validate_pass.py`, and paste the output
  (`rules/10_execution.md` §4).
- **Leaving a machine, or starting the day?** `what_changed.py`.
- **A rule seems not to be applying?** `deploy_LLM_contract.py --check` first — the
  usual cause is an edit that was never deployed.

## Why `what_changed.py` is not a flag on an existing script

Recorded because §4 requires the reasoning when a new script is added.
`validate_pass.py` compares changed files against `HEAD` *inside one repository* and
reports damage; it cannot see other folders and says nothing about push state.
`deploy_LLM_contract.py --doctor` reports this machine's contract-install state, not
project activity — folding workspace reporting into the contract installer would blur
a script whose single job is delivering rules. Neither covers folders that are not
git repositories, which is the case that matters most, because nothing else in this
project can see them.

## Revision history

| Version | Date | Tool | R## | Change |
|---|---|---|---|---|
| 01 | 2026-10-06 | claude-code | R28 | Created — the inventory §4 has required since the rule was written. Five scripts registered, with the reasoning for `what_changed.py` being new rather than a flag |
| 02 | 2026-11-01 | antigravity | R6 | Updated `deploy_LLM_contract.py` row to reflect multi-machine deployment and `--check` of all 9 skills (`skills/*/SKILL.md`, 27 targets total) and `validate_pass.py` row to reflect v8.0 `*_handoff.md` punctuation exemption and 9-key schema check |
| 03 | 2026-11-11 | antigravity | R5 | Updated `deploy_LLM_contract.py` row for Contract v8.1 (`~/.gemini/config/plugins/agent-governance/` stripped rule bundle + open-workspace Turn-1 fast path, 35 targets total) |
| 04 | 2026-11-13 | antigravity | R15 | Updated `deploy_LLM_contract.py` (`ag_rule_text()` prepends `trigger: always_on` frontmatter so Antigravity sets `CORTEX_MEMORY_TRIGGER_ALWAYS_ON` on all 7 plugin rule files, added `plugin.json` metadata, and trimmed Project Mode startup to 1 parallel `handoff.md` + `git status` check) |
| 05 | 2026-11-17 | antigravity | R1 | Updated `validate_pass.py` row for `docs/mockups/{project}_{topic}_mockup.<html|svg|png>` naming, `.png` header, and `.html`/`.svg` prose-exemption checks (`tests/test_validate_pass.py`) |
| 06 | 2026-11-24 | antigravity | R11 | Updated `deploy_LLM_contract.py` row for `RETIRED_SKILLS` (`kickoff_eng_review` → `eng_review`) pruning and `--check`/`--doctor` detection |
| 07 | 2026-11-27 | antigravity | R16 | Updated `deploy_LLM_contract.py` row for 8 canonical skills (33 targets total) and `RETIRED_SKILLS` adding `deepen_project` |
