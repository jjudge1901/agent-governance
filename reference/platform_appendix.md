# Platform Appendix

Companion to the Agent Operating Contract v8.0. Install, enforcement, and host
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
│   └── 60_multi-agent.md            always
├── skills/                      ← EDIT — 9 canonical skills (*/SKILL.md)
├── reference/                   ← never loaded
│   ├── platform_appendix.md · runbook.md · revision_history.md · abbreviations.md
├── scripts/
│   ├── build_agents.py              merges sources → AGENTS.md for Codex
│   ├── deploy_LLM_contract.py       copies rules + skills into each tool's location (27 targets)
│   ├── validate_pass.py             post-pass damage check
│   └── what_changed.py              cross-project uncommitted/unpushed audit
├── traps/                       ← adherence tests + fixtures
├── .gitattributes               ← forces LF (see §4)
└── AGENTS.md                    ← GENERATED — do not edit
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
| **Antigravity** | `~/.gemini/GEMINI.md` globally; `.agents/rules/*.md` only inside an **open workspace** | `~/.gemini/GEMINI.md` — a **single file** | **12,000 chars per rule file** |
| **Claude Code** | `CLAUDE.md`, `CLAUDE.local.md`, `.claude/rules/*.md` | `~/.claude/` | 4 MiB; adherence drops past ~200 lines/file |
| **Codex** | `AGENTS.override.md` then `AGENTS.md`, merged root → cwd | `~/.codex/AGENTS.md` | 32 KiB combined |

Claude Code does **not** read `AGENTS.md`. `deploy_LLM_contract.py` adds
`@~/.claude/rules/AGENTS.core.md` to your `CLAUDE.md` and reports if it is missing.
Codex reads no `rules/` directory at all, which is why `build_agents.py` exists.

**Antigravity globally reads one file and no folder.** `~/.gemini/.agent/rules/` and
`~/.gemini/.agents/rules/` are not read unless `~/.gemini` is the open workspace —
verified empirically: six files placed there produced `Rules (1)` in the panel. So
Antigravity gets a managed block inside `GEMINI.md` instead: the eleven rule names
inline, plus absolute pointers to `AGENTS.core.md` and `rules/`. Roughly 440 tokens,
against a customization budget where 45 skills already consume ~28%. Everything
outside the `<!-- BEGIN agent-governance -->` markers is preserved untouched.

That budget matters: Antigravity states *"if the budget is exceeded, large
customizations will be truncated automatically."* Truncation is silent, so the
pointer form — which costs almost nothing and loads the bulk as a file read — is the
safer shape here, not just the cheaper one.

`20_documents.md` and `30_artifacts.md` carry `paths:` frontmatter, which Claude
Code honors natively. Antigravity's activation modes are set in its UI — the docs
describe Always On / Glob / Model Decision / Manual but do not publish the
frontmatter keys, so set them there. `build_agents.py` strips the frontmatter for
Codex, which would not understand it.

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
Antigravity's 12,000-character cap. `.gitattributes` pins `* text eol=lf`, and
`build_agents.py` and `deploy_LLM_contract.py` both write `\n` explicitly. Without this, a file
that fits on one machine can silently exceed the limit on another after a clone.

---

## 5. Verifying an install

```bash
python scripts/deploy_LLM_contract.py --check       # installed copies match the repo
python scripts/build_agents.py --check  # merged AGENTS.md is current
```

Then the quote test: ask each tool to quote rule **N11** verbatim. A loaded
contract can be quoted; a summarized one cannot. Use the newest rule — an older one
can be reconstructed from general training and will give a false pass. In Claude
Code, `/context` lists what actually loaded under *Memory files*.
