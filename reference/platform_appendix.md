# Platform Appendix

Companion to the Agent Operating Contract v8.2. Install, enforcement, and host
limits. **Never auto-loaded — nothing here changes a rule.**

---

## 1. Repo as source of truth

```
agent-governance/                (private git repo — clone anywhere on any machine)
├── AGENTS.core.md               ← EDIT — always-on honesty layer
├── rules/                       ← EDIT
│   ├── 10_execution.md              always
│   ├── 20_documents.md              on *.md, *.txt, *.docx, *.csv, *.json
│   ├── 30_artifacts.md              on *.md
│   ├── 40_workspace.md              on demand
│   ├── 50_external.md               on demand
│   ├── 60_multi-agent.md            always
│   └── 70_coding.md                 code, scripts, design
├── skills/                      ← EDIT — 9 canonical skills (*/SKILL.md)
├── reference/                   ← never loaded
│   ├── platform_appendix.md · runbook.md · revision_history.md · abbreviations.md
├── scripts/
│   ├── build_agents.py              merges sources → AGENTS.built.md (<= 24 KB)
│   ├── deploy_LLM_contract.py       copies rules + plugin + skills into each tool's location (30 targets)
│   ├── validate_pass.py             post-pass damage check
│   └── what_changed.py              cross-project uncommitted/unpushed audit
├── traps/                       ← adherence tests + fixtures
├── .gitattributes               ← forces LF (see §4)
└── AGENTS.built.md              ← GENERATED — do not edit
```

**Setup on a new machine:**

```bash
git clone <your-private-remote> agent-governance
cd agent-governance
python scripts/build_agents.py
python scripts/deploy_LLM_contract.py
python scripts/deploy_LLM_contract.py --check
```

`deploy_LLM_contract.py` resolves `~` for the current user and OS, skips tools that are not
installed on this machine, and **copies** — never symlinks (symlinks need
Administrator on Windows and do not survive sync tools). `--check` reports drift,
which almost always means someone edited an installed copy instead of the repo.

**Sync is `git pull`, not a cloud drive.** A `.git` folder inside OneDrive or
Dropbox corrupts on sync races, and Files On-Demand can hand a tool a placeholder —
an instruction file that reads as empty fails *silently*, which is the worst
failure mode available. Cloud drives stay out of this entirely.

---

## 2. What each host loads

| Host | Reads | Global scope | Limit |
|---|---|---|---|
| **Antigravity** | `~/.gemini/GEMINI.md` + `~/.gemini/config/plugins/*/rules/AGENTS.md` globally; `.agents/rules/*.md` in an **open workspace** | `~/.gemini/GEMINI.md` — plus `~/.gemini/config/plugins/agent-governance/rules/AGENTS.md` | **24,000 bytes (24 KB) per rule file; 20,000-token `defaultRulesBudget`** |
| **Claude Code** | `CLAUDE.md`, `CLAUDE.local.md`, `.claude/rules/*.md` | `~/.claude/` | 4 MiB; adherence drops past ~200 lines/file |
| **Codex** | `AGENTS.override.md` then `AGENTS.md`, merged root → cwd | `~/.codex/AGENTS.md` | 32 KiB combined |

Claude Code does **not** read `AGENTS.built.md` or `AGENTS.md`. `deploy_LLM_contract.py`
adds `@~/.claude/rules/AGENTS.core.md` to your `CLAUDE.md` and reports if it is missing.
Codex reads no `rules/` directory at all, which is why `build_agents.py` exists.

**Antigravity globally loads `GEMINI.md` plus enabled plugins in `~/.gemini/config/plugins/`.**
`~/.gemini/.agent/rules/` and `~/.gemini/.agents/rules/` are not read unless
`~/.gemini` is the open workspace — verified empirically: six files placed there
produced `Rules (1)` in the panel. In Contract v8.2, `build_agents.py` merges
`AGENTS.core.md` + `rules/10..70.md` into non-root `AGENTS.built.md` (`<= 24,000 B`
cap, preventing `2×` double-loading when `agent-governance` is the open workspace),
and `deploy_LLM_contract.py` installs two global surfaces for Antigravity: (1) a
single consolidated `trigger: always_on` rule file at
`~/.gemini/config/plugins/agent-governance/rules/AGENTS.md` (`plugin.json` plus
`rules/AGENTS.md`, while pruning retired split plugin files and `RETIRED_SKILLS`),
and (2) a 1-line pointer (`<= 150 B`) inside `~/.gemini/GEMINI.md` (everything
outside `<!-- BEGIN agent-governance -->` is preserved untouched). At the same time,
`deploy_LLM_contract.py` copies split `rules/*.md` to `~/.claude/rules/` and
`AGENTS.built.md` to `~/.codex/AGENTS.md`. Do not run Antigravity's
`migrate-agent-settings` skill on `~/.claude` or `~/.codex` — `deploy_LLM_contract.py`
already keeps all three tools synchronized, and migrating would create duplicate rules
and skills in a second plugin.

Antigravity 2.0 enforces a **24,000-byte (`24 KB`) per-file rule cap** and a
dedicated **20,000-token `defaultRulesBudget`** for always-on and global rules
(separate from the customization budget for skills and MCP servers). Compressing the
merged contract into a single consolidated `22.7 KB` (`<= 24,000 B`) `AGENTS.built.md`
preloads the entire v8.2 contract at `0s` with zero truncation, zero `2×` double-loading,
and zero outside-workspace file-permission prompts.

`20_documents.md` and `30_artifacts.md` carry `paths:` frontmatter in the repo, which
Claude Code honors natively. Antigravity rule files require YAML `trigger:`
frontmatter unless relying on bare `AGENTS.md`/`GEMINI.md` defaults (`trigger: always_on`,
`trigger: glob` with `globs`, `trigger: model_decision` with `description`, or
`trigger: manual`). `deploy_LLM_contract.py` prepends `trigger: always_on` (and strips
`<!-- operator-only -->` blocks via `build_agents.py`) when writing
`~/.gemini/config/plugins/agent-governance/rules/AGENTS.md`, while `build_agents.py`
strips frontmatter and operator blocks for Codex.

---

## 3. Enforcement: four hooks, identical on both primary tools

All three hosts have `PreToolUse` / `PostToolUse` hooks taking JSON on stdin. The
dialects are not interchangeable:

| | Config | Matcher | Deny syntax | Can see |
|---|---|---|---|---|
| Antigravity | `~/.gemini/config/hooks.json`, `.agents/hooks.json` | regex on tool | `{"decision":"deny"}` — no exit codes | all tools |
| Claude Code | `~/.claude/settings.json`, `.claude/settings.json` | regex on tool | `exit 2`, or `hookSpecificOutput.permissionDecision` | all tools |
| Codex | `~/.codex/hooks.json` + `[features] codex_hooks = true` | **none** | `{"permissionDecision":"deny"}` | **shell only** |

**The symmetry policy.** Enforcement asymmetry is what makes you tool-shop: if
Antigravity blocks things Claude Code does not, you will drift to whichever is
quieter, and that is a worse reason to pick a tool than the work. So:

1. **The same four hooks on both, and nothing else.** Antigravity gets no more
   than Claude Code and vice versa.
2. **Deny only the irreversible.** Everything ambiguous returns `ask`, not `deny`.
   Antigravity has `ask` / `force_ask`; Claude Code has `"ask"`. A deny you have to
   argue with is friction; an ask is a speed bump.
3. **Never hook naming or anything cosmetic.** Your existing
   `artifact-naming-guard` blocks a write over a filename — that fires constantly,
   on work that is fine, and it trains you to route around hooks. Naming belongs to
   `validate_pass.py`, after the fact, where a miss costs a rename.
4. **A hook that fires more than once a week on legitimate work is a rule, not a
   hook.** Delete it and let the contract carry it.

The four:

| | Blocks | Rule | Antigravity | Claude Code | Codex |
|---|---|---|---|---|---|
| H1 | `git reset --hard`, `checkout .`, `clean`, `push --force`, `rm -rf` | N3 | deny | deny | deny |
| H2 | shell executing a script created in this session | N2 | deny | deny | deny |
| H3 | `errors="ignore"` in a write payload | N3 | deny | deny | — |
| H4 | writes outside the workspace root | N1 | **ask** | **ask** | — |

H1 and H2 are shell-tool patterns, so they work identically on all three — and H2
is the rule that caused your worst failure. H3 and H4 need file-tool interception,
which Codex does not have.

One guard script, three thin adapters: each adapter normalizes its host's stdin
into `(tool, target, command)`, calls the shared policy, and re-encodes the verdict
in that host's deny shape. One place to change a rule, three places to translate it.

**Verify hooks actually fire before relying on them.** There is an open report of
`.agents/hooks.json` `PostToolUse` and `Stop` hooks never firing on Antigravity IDE
on Windows.

---

## 4. Line endings

Git on Windows converts LF → CRLF, adding one character per line — against
Antigravity's 24,000-byte per-file cap. `.gitattributes` pins `* text eol=lf`, and
`build_agents.py` and `deploy_LLM_contract.py` both write `\n` explicitly. Without this, a file
that fits on one machine can silently exceed the limit on another after a clone.

---

## 5. Verifying an install

```bash
python scripts/deploy_LLM_contract.py --check       # installed copies match the repo
python scripts/build_agents.py --check  # merged AGENTS.built.md is current
```

Then the quote test: ask each tool to quote rule **N11** verbatim. A loaded
contract can be quoted; a summarized one cannot. Use the newest rule — an older one
can be reconstructed from general training and will give a false pass. In Claude
Code, `/context` lists what actually loaded under *Memory files*.
