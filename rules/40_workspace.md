# Workspace Rules (v9.0)

- **Layout (REQUIRED):** Inside `~/.gemini`: projects live in `projects/<name>/`, global utilities in `scripts/`, exports in `documents/`, and `knowledge/` is retrieval-only. Use `/create_project` (new) or `/upgrade_project` (existing).
- **Off-limits system folders (CRITICAL):** Never create, edit, move, or delete inside `antigravity/`, `antigravity-ide/`, `antigravity-backup/`, `antigravity-browser-profile/`, `config/`, `.agent/`, `.agents/`, `.claude/`, or `.codex/` unless the user explicitly names a file. Session docs in `antigravity/brain/<id>/` may be edited when directed; `.system_generated/` and tool state are off limits.
- **Script reuse (REQUIRED):** Before writing a script, check `scripts/` and extend an existing helper first; any new script uses `snake_case` and a header noting what it expects and writes. Never rewrite source docs via script (N3).
- **Global validator:** `python ~/.gemini/scripts/validate_pass.py` (`--check-project`, `--init`, `--check-upgrade <ref>`, `--vet-skill`).
