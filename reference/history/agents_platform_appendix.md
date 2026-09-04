# Agents Platform Appendix

Companion to `AGENTS_v5.0.md`. Install locations and enforcement per host.
**Nothing in this file changes a rule in the contract.**

---

## 1. The layout

One source of truth, three thin pointers. Never maintain three copies.

```
<workspace or repo root>/
├── AGENTS.md                       ← the contract (Codex + Antigravity read this)
├── CLAUDE.md                       ← one line: @AGENTS.md
├── .agents/rules/
│   └── governance.md               ← one line: @../../AGENTS.md
├── agents_platform_appendix.md     ← this file (not auto-loaded)
└── scripts/validate_pass.py        ← the post-run validator
```

For machine-wide defaults instead of per-repo, put the contract at
`~/.codex/AGENTS.md` and point the other two hosts at that absolute path.

---

## 2. What each host actually loads

| Host | Reads | Global scope | Limit |
|---|---|---|---|
| **Codex** | `AGENTS.override.md`, then `AGENTS.md`, merged root → cwd, nearest wins | `~/.codex/AGENTS.md` (or `$CODEX_HOME`) | 32 KiB combined, `project_doc_max_bytes` |
| **Claude Code** | `CLAUDE.md` and `CLAUDE.local.md`, every dir from root down to cwd | `~/.claude/CLAUDE.md` | loads to 4 MiB; adherence drops past ~200 lines |
| **Antigravity** | `.agents/rules/*.md` (workspace), `GEMINI.md` (global) | `~/.gemini/GEMINI.md` | **12,000 characters per rule file** |

`AGENTS_v5.1.md` is 11,610 characters / 174 lines — inside every limit above, but **only 390 characters under Antigravity's 12,000 ceiling**. That is the binding constraint on this contract. Before adding any rule, cut one, or move the addition to a path-scoped rule or a skill. Check with `wc -m` and treat 11,500 as the working limit.

### The three gotchas

1. **Claude Code does not read `AGENTS.md`.** It reads `CLAUDE.md`. This is documented behavior, not a bug — the fix is a `CLAUDE.md` whose entire content is the import:

   ```markdown
   @AGENTS.md

   ## Claude Code specifics
   Enforcement for N1/N2/N3 lives in .claude/settings.json.
   ```

   A symlink (`ln -s AGENTS.md CLAUDE.md`) also works, **but on Windows it needs Administrator or Developer Mode** — use the import.

2. **Antigravity's official rules path is `.agents/rules/`** (with legacy support for `.agent/rules/`), and its global file is `~/.gemini/GEMINI.md`. Workspace rules have four activation modes; set this one to **Always On** in the Antigravity UI. The published docs describe the modes but do not publish the frontmatter keys, so set it in the UI rather than guessing at YAML.

3. **Codex prefers `AGENTS.override.md`** over `AGENTS.md` in the same directory, and stops merging once combined instruction files hit 32 KiB. If you ever add long project files, the global contract is what gets dropped first.

### Optional: make Codex read the file under any name

```toml
# ~/.codex/config.toml
project_doc_fallback_filenames = ["AGENTS.md", "CLAUDE.md"]
project_doc_max_bytes = 65536
```

---

## 3. Where the file lives today, and why that is a problem

The current file sits at
`~/.gemini/knowledge/antigravity_governance/artifacts/AGENTS_v4.0.md`.

No host loads rules from there. `knowledge/` is a retrieval index — the contract may be *retrieved* from it, but it is not *applied* from it, so nothing in it binds a run. This also contradicts §8 of the contract itself, which reserves `knowledge/` for retrieval only.

Keep the versioned history there. Install the live copy at one of the paths in §1.

---

## 4. Enforcement: what can actually be blocked

Rules are context, not enforcement, on every one of these hosts. A rule you can enforce mechanically should be.

| Rule | Antigravity | Claude Code | Codex |
|---|---|---|---|
| N1 git required | pre-tool hook | `PreToolUse` hook | validator + habit |
| N2 no author-and-run script | hook on shell tool | `PreToolUse` on `Bash` | sandbox prompt only |
| N3 destructive git / `rm` | `deletion-protection` hook | `permissions.deny` | approval prompt |
| N3 `errors="ignore"` | hook on write | `PreToolUse` on `Write\|Edit` | validator, after the fact |
| N4/N6 false completion | — | — | **validator only** |
| N5 self-answered flags | — | — | **validator only** |
| §5 artifact naming | `artifact-naming-guard` | `PreToolUse` on `Write` | validator |

The bottom three rows are why `validate_pass.py` exists. No host can block a false "verified" — only a check after the pass can catch it.

### Claude Code enforcement

`.claude/settings.json` (project) or `~/.claude/settings.json` (user):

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
      {
        "matcher": "Write|Edit",
        "hooks": [
          { "type": "command", "command": "python3 .claude/hooks/validate_artifact.py" }
        ]
      }
    ]
  }
}
```

A `PreToolUse` hook receives the tool call as JSON on stdin and **blocks the call by exiting 2**, with stderr shown to the agent. Your existing Antigravity `validate_artifact.py` can be reused: it needs a shim to read Claude Code's stdin shape (`tool_name`, `tool_input.file_path`) instead of Antigravity's.

### Codex enforcement

Codex has no pre-tool-call hook to block on. Enforcement there is the sandbox and approval prompt plus `validate_pass.py` run after each pass. Treat Codex as the host where the contract is doing the most work unaided — which is the argument for keeping the contract prescriptive.

---

## 5. Verification that the install worked

Do not assume any of this loaded. Check, per host:

- **Claude Code** — run `/context` and confirm `CLAUDE.md` appears under *Memory files*. `/memory` opens it.
- **Codex** — ask the agent to quote rule **N8** verbatim. If it paraphrases, the file did not load.
- **Antigravity** — same quote test, plus confirm the rule shows as Always On in the rules panel.

The quote test is the real check on all three: a loaded contract can be quoted, a summarized one cannot.
