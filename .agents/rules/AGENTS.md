# agent-governance — Repo-Local Rules (Antigravity)

These rules apply **only** when working inside `agent-governance` (kept out of the global contract so other projects do not pay for them):

- **Contract amendments:** Editing `AGENTS.core.md` or `rules/*.md` requires explicit user go-ahead, a version bump across sources + `scripts/deploy_LLM_contract.py`, a `reference/revision_history.md` row naming the answering failure, and a full-repo alignment audit across `rules/`, `skills/`, `hooks/`, `scripts/`, `traps/`, and `docs/`. Propose only; do not apply silently.
- **Live deployment gate:** Rule/skill/hook edits are not live until you run:
  1. `python scripts/build_agents.py` (never edit `AGENTS.built.md` directly)
  2. `python scripts/deploy_LLM_contract.py`
  3. `python scripts/deploy_LLM_contract.py --check` (`All installed copies match the repo.`)
  4. `python -m unittest discover -s tests -v` and `python scripts/validate_pass.py --check-project`
- **Public repo hygiene:** Never commit employer names, internal project names, personal emails, or local `C:\Users\...` paths.
- **Never edit:** `traps/fixtures/brain_encoding_notes.md` (deliberate mojibake test fixture) or parked `reference/export_to_word.md`.
