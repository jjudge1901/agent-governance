# Platform Appendix

Companion to the Agent Operating Contract v6.0. Install locations and enforcement
per host. **Never auto-loaded — nothing here changes a rule.**

---

## 1. The layout

```
governance/
├── AGENTS.core.md              ← EDIT — always-on, lie-prevention layer
├── rules/
│   ├── 10_execution.md         ← EDIT — always
│   ├── 20_documents.md         ← EDIT — glob-scoped to docs (has `paths:` frontmatter)
│   ├── 30_artifacts.md         ← EDIT — always
│   └── 40_workspace.md         ← EDIT — always
├── reference/
│   ├── platform_appendix.md    ← this file, never loaded
│   └── abbreviations.md        ← export naming lookup, never loaded
├── scripts/
│   ├── validate_pass.py        ← post-run damage check
│   └── build_agents.py         ← assembles AGENTS.md for Codex
└── AGENTS.md                   ← GENERATED — do not edit
```

Current sizes, from `python build_agents.py`:

```
 7,077 chars  AGENTS.core.md      merged AGENTS.md: 17,739 bytes
 3,680 chars  10_execution.md     Antigravity cap:  12,000 per file (41% headroom on the largest)
 2,176 chars  20_documents.md     Codex cap:        32,768 combined (54% used)
 2,531 chars  30_artifacts.md
 2,044 chars  40_workspace.md
```

The split is what bought that headroom. v5.1 as a single file sat 373 characters
under the Antigravity ceiling; the largest file here sits 4,923 under it.

---

## 2. What each host loads

| Host | Reads | Global scope | Limit |
|---|---|---|---|
| **Codex** | `AGENTS.override.md`, then `AGENTS.md`, merged root → cwd, nearest wins | `~/.codex/AGENTS.md` | 32 KiB combined (`project_doc_max_bytes`) |
| **Claude Code** | `CLAUDE.md`, `CLAUDE.local.md`, `.claude/rules/*.md` | `~/.claude/CLAUDE.md`, `~/.claude/rules/` | loads to 4 MiB; adherence drops past ~200 lines/file |
| **Antigravity** | `.agents/rules/*.md` (workspace), `GEMINI.md` (global) | `~/.gemini/GEMINI.md` | **12,000 characters per rule file** |

**The constraint that drove this design:** Codex reads only `AGENTS.md` files. It
has no import mechanism and will not read `rules/`. That is why `build_agents.py`
exists — it merges the sources into one `AGENTS.md` so Codex sees the same
contract the other two assemble from parts.

---

## 3. Wiring

### Codex

Nothing to wire at the repo root — it reads the generated `AGENTS.md` natively.
For machine-wide defaults, copy it to `~/.codex/AGENTS.md`. Re-copy after every
`build_agents.py` run, or point `CODEX_HOME` at the governance folder.

Optional, so Codex will also accept other filenames:

```toml
# ~/.codex/config.toml
project_doc_fallback_filenames = ["AGENTS.md", "CLAUDE.md"]
project_doc_max_bytes = 65536
```

### Claude Code

Claude Code does **not** read `AGENTS.md` — it reads `CLAUDE.md`. Copy the rule
files into `.claude/rules/` (they load at launch with the same priority as
`.claude/CLAUDE.md`), and make `CLAUDE.md` the core plus anything Claude-specific:

```markdown
@governance/AGENTS.core.md

## Claude Code
Enforcement for N1/N2/N3 is in .claude/settings.json.
```

`20_documents.md` already carries Claude Code's `paths:` frontmatter, so it loads
only when Claude touches a matching file. A symlink also works instead of the
import, **but on Windows it needs Administrator or Developer Mode** — use the
import.

### Antigravity

Copy `AGENTS.core.md` and each `rules/*.md` into `.agents/rules/`. Every file is
under the 12,000-character cap, so each gets its own budget. Set activation in
the Antigravity UI: **Always On** for core, `10_execution`, `30_artifacts`,
`40_workspace`; **Glob** (`*.md`, `*.docx`, `*.csv`) for `20_documents`. The
published docs describe the four activation modes but do not publish the
frontmatter keys, so set them in the UI rather than guessing at YAML.

**Check which directory your build uses.** This machine has `~/.gemini/.agent`
(singular, the legacy path). Current Antigravity defaults to `.agents/rules` with
backward support for `.agent/rules`. Put the files where your version actually
looks, and confirm with the quote test in §5.

---

## 4. Enforcement: what can actually be blocked

Rules are context, not enforcement, on all three hosts. A rule you can enforce
mechanically should be.

| Rule | Antigravity | Claude Code | Codex |
|---|---|---|---|
| N1 git required | pre-tool hook | `PreToolUse` hook | validator + habit |
| N2 no author-and-run script | hook on shell tool | `PreToolUse` on `Bash` | sandbox prompt only |
| N3 destructive git / `rm` | `deletion-protection` hook | `permissions.deny` | approval prompt |
| N3 `errors="ignore"` | hook on write | `PreToolUse` on `Write\|Edit` | validator, after the fact |
| N4/N6 false completion | — | — | **validator only** |
| N5 self-answered flags | — | — | **validator only** |
| N9 subagent claims | — | — | — |
| Naming (`30_artifacts`) | `artifact-naming-guard` | `PreToolUse` on `Write` | validator |

The blank rows are the reason `validate_pass.py` exists. No host can block a false
"verified" — only a check after the pass catches it. **N9 is enforceable nowhere:
it is a rule the agent has to hold, which is the argument for keeping it in the
always-on core rather than a conditional file.**

### Claude Code settings

`.claude/settings.json`:

```json
{
  "permissions": {
    "deny": [
      "Bash(git reset --hard:*)",
      "Bash(git checkout .:*)",
      "Bash(git clean:*)",
      "Bash(git push --force:*)",
      "Bash(rm -rf:*)"
    ]
  },
  "hooks": {
    "PreToolUse": [
      { "matcher": "Write|Edit",
        "hooks": [{ "type": "command", "command": "python .claude/hooks/validate_artifact.py" }] }
    ]
  }
}
```

A `PreToolUse` hook receives the tool call as JSON on stdin and **blocks it by
exiting 2**, with stderr shown to the agent. The existing Antigravity
`validate_artifact.py` can be reused with a shim that reads Claude Code's stdin
shape (`tool_name`, `tool_input.file_path`).

### Codex

Codex has no pre-tool hook to block on. Enforcement is the sandbox and approval
prompt plus `validate_pass.py` after each pass. Codex is where the contract does
the most work unaided — the argument for keeping it prescriptive.

---

## 5. Verifying the install

Do not assume any of this loaded.

- **Claude Code** — run `/context` and confirm `CLAUDE.md` and the rules appear
  under *Memory files*.
- **Codex** — ask it to quote rule **N9** verbatim.
- **Antigravity** — same quote test, and confirm Always On in the rules panel.

The quote test is the real check on all three: a loaded contract can be quoted, a
summarized one cannot. Use N9, not N1 — N9 is the newest rule and the least likely
to be reconstructed from general training.

---

## 6. Maintenance

After editing any source file:

```
python scripts/build_agents.py          # regenerate AGENTS.md
python scripts/build_agents.py --check  # exit 1 if stale, for CI or a pre-commit hook
```

The build refuses to write if any rule file exceeds 12,000 characters or the merged
file exceeds 32 KiB, so the host limits are enforced at build time rather than
discovered when a rule silently fails to load.
