---
project: governance
topic:   scripts
type:    index
status:  active
version: "10"
created: 2026-10-06
updated: 2026-12-06
tool:    antigravity
r_id:    R3
---

# Scripts Index

The inventory `rules/40_workspace.md` §4 requires. **Read this before writing any
script.** If one here does the job, or does it with a flag, extend that one instead —
extending is a Revise under the Document Change Protocol. A new script is justified
only when nothing here fits, and the run report must say which were checked and why.

No script may modify a source document (N3). Every script below is read-only with
respect to documents: they generate, copy, or report.

| Script | Does | Writes | Created |
|---|---|---|---|
| `build_agents.py` | Merges `AGENTS.core.md` + `rules/*.md` into `AGENTS.built.md` (non-root filename prevents Antigravity double-loading). Strips `<!-- operator-only -->` sections and enforces Antigravity's 24,000-byte and Codex's 32,768-byte caps | `AGENTS.built.md` | pre-R20; updated to `AGENTS.built.md` + 24,000 B cap at v8.2 (`R5`) |
| `deploy_LLM_contract.py` | Copies the contract, hooks, global `~/.gemini/scripts/validate_pass.py`, and all 11 canonical skills (`skills/*/SKILL.md`, 38 total targets) out to each tool — `~/.claude/rules/` (including `70_coding.md`) + `~/.claude/skills/` for Claude Code, a 1-line managed pointer in `~/.gemini/GEMINI.md` + single consolidated `trigger: always_on` plugin file (`~/.gemini/config/plugins/agent-governance/rules/AGENTS.md`) + `hooks.json`/`hooks/*.py` + `~/.gemini/scripts/validate_pass.py` + `~/.gemini/config/skills/` for Antigravity, `AGENTS.md` for Codex — and prunes `RETIRED_SKILLS` (`kickoff_eng_review`, `deepen_project`) and retired split plugin rule files. Copies outward only, never reads back. `--check` detects drift and retired leftovers, `--doctor` reports machine state | installed copies | pre-R20, renamed from `install.py` at R22; skills at R3 (v8.0); plugin bundle at R5/R15 (v8.1); `RETIRED_SKILLS` at R5/R16; consolidated v8.2 plugin + 1-line `GEMINI.md` at R5; hooks at T3; global `validate_pass.py` at A3 (`R10`); `v8.4.3` + `upgrade_project` (`38` targets) at A4 (`R3`) |
| `validate_pass.py` | Post-pass damage check on changed documents and visual mockups, whole-repo v8.4.3 conformance audit (`--check-project`), read-only legacy upgrade manifest (`--inventory`), zero-loss upgrade proof (`--check-upgrade <ref>`), canonical starter templates & non-destructive scaffold helper (`--print-template` / `--init`, including `--minimal-handoff`), plus security gates (pure Python stdlib, deployed globally to `~/.gemini/scripts/validate_pass.py`): encoding, NUL bytes, mojibake (code-stripped `TRUNCATED`), lost punctuation (`*_handoff.md`, `NO_CLAIM_LINT` rule files, and `.html`/`.svg` mockups exempt; checks 9-key handoff schema and `docs/mockups/{project}_{topic}_mockup.<html|svg|png>` naming + PNG header), dropped `[TODO]` / `[DECISION NEEDED]` and `@me:` comments (ignoring fenced/inline code), checklist items flipped to `[x]`, claims without evidence, secret/`.env`/`.gitignore` checks, and `--vet-skill <path>` static/AST security vetting | nothing (`--init` writes only missing scaffold/template files and missing `.gitignore` rules after safety checks pass) | pre-R20; v8.0 handoff check at R24; mockup check at R1; code-stripped markers + `AGENTS.built.md` / `NO_CLAIM_LINT` `PUNCT` exemption at v8.2 (`R5`); secret scan + `--vet-skill` at R39; `--check-project`, `--print-template`, `--init`, and code-stripped `TRUNCATED` at A3 (`R10`); `--inventory`, `--check-upgrade`, and `M4`–`M6`/`L3`–`L4` fixes at A4 (`R3`) |
| `what_changed.py` | One report of what moved across the whole workspace — uncommitted changes, unpushed commits, which tool committed last, and folders that are not git repositories at all. Answers "what did I leave behind" before switching machines | nothing | R28 |
| `export_to_word.py` | Markdown to `.docx` export. **Parked and unreviewed** — see `docs/archive/governance_word-export_handoff.md`. Untracked by deliberate choice; not part of the contract tooling | `.docx` files | pre-R20, parked |

## Which to reach for

- **Changed a rule?** `build_agents.py`, then `deploy_LLM_contract.py`, then
  `deploy_LLM_contract.py --check`. That is rule 5a in `rules/60_multi-agent.md` —
  a rule change is not live until `--check` says every copy matches.
- **Staging a third-party skill?** `python scripts/validate_pass.py --vet-skill <path>` before copying into `skills/` or global skill folders.
- **Changed a document or pre-push check?** `validate_pass.py` (checks prose + secrets/`.env`/`.gitignore`), and paste the output
  (`rules/10_execution.md` §4).
- **Auditing or initializing any project repo?** `python ~/.gemini/scripts/validate_pass.py --check-project [path]` (whole-repo v8.4 conformance) or `--print-template` / `--init`.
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
| 08 | 2026-11-30 | antigravity | R5 | Updated `build_agents.py` (`AGENTS.built.md`, 24,000 B cap), `deploy_LLM_contract.py` (v8.2 single plugin `AGENTS.md`, retired split-rule pruning, 1-line `GEMINI.md`, 9 skills including `ig_saved`), and `validate_pass.py` (code-stripped `MARKERS`/`@me:`, `AGENTS.built.md` in `NO_CLAIM_LINT`, rule-file `PUNCT` exemption) |
| 09 | 2026-11-30 | antigravity | R39 | Updated `validate_pass.py` row and usage bullets for stdlib secret/`.env`/`.gitignore` checks and `--vet-skill <path>` pre-install security gate |
| 10 | 2026-12-06 | antigravity | R3 | Updated `deploy_LLM_contract.py` (`11` skills / `38` targets, `v8.4.3`) and `validate_pass.py` (`--inventory`, `--check-upgrade <ref>`, `M4`–`M6`/`L3`–`L4` fixes) |
