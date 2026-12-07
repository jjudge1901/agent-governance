# agent-governance

Operating contract for AI agents across Antigravity, Claude Code, and Codex.
Private repo; this clone is the source of truth on every machine.

```bash
python scripts/build_agents.py     # regenerate AGENTS.built.md (<= 24 KB)
python scripts/deploy_LLM_contract.py          # copy rules + plugin + hooks + global validator + skills into each tool's location (38 targets: plugin rules + hooks + validator + 11 skills)
python scripts/deploy_LLM_contract.py --check  # verify installed copies match this repo
python ~/.gemini/scripts/validate_pass.py      # post-pass damage check & --check-project / --inventory / --check-upgrade (run in any work repo)
```

Edit `AGENTS.core.md`, `rules/*.md`, `hooks/*`, and `skills/*/SKILL.md`. Never edit `AGENTS.built.md` — it is generated.
`reference/` is for humans and is never loaded by any agent.
Changelog: `reference/revision_history.md`. Recovery: `reference/runbook.md`.
Adherence tests: `traps/`.
