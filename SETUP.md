# Setup

This repo is the source of truth for the agent operating contract. **No tool reads
it directly** — `deploy_LLM_contract.py` copies outward into each tool's own config location.
Edit here, run install, never edit an installed copy.

---

## New machine

```bash
git clone https://github.com/jjudge1901/agent-governance.git
cd agent-governance
python scripts/deploy_LLM_contract.py --doctor      # what does this machine look like?
python scripts/build_agents.py          # generate AGENTS.built.md (<= 24 KB)
python scripts/deploy_LLM_contract.py               # write into each tool found
python scripts/deploy_LLM_contract.py --check       # confirm
```

Clone it anywhere you'll be comfortable editing it. On the primary machine it lives
at `~/.gemini/projects/agent-governance` so Antigravity can open it natively.

`--doctor` is the answer to "does this machine match?" It reports OS, Python, the
git remote and branch, whether the tree is clean, which tools are installed, where
each installed copy is, whether they match the repo, and whether `GEMINI.md` still
points at anything superseded. Run it first on any machine you're unsure about.

## Where each tool actually reads

| Tool | Location | Form |
|---|---|---|
| **Antigravity** | `~/.gemini/GEMINI.md` + `~/.gemini/config/plugins/agent-governance/rules/AGENTS.md` + `~/.gemini/config/plugins/agent-governance/hooks.json` + `~/.gemini/scripts/validate_pass.py` + `~/.gemini/config/skills/*/SKILL.md` | 1-line pointer + consolidated `trigger: always_on` plugin rule (`<= 24 KB`) + hooks + global validator + 12 skills |
| **Claude Code** | `~/.claude/rules/*.md` + `~/.claude/skills/*/SKILL.md` + `~/.claude/CLAUDE.md` | 8 rule files + 12 skills, plus an import line |
| **Codex** | `~/.codex/AGENTS.md` | one merged file |

Antigravity ignores `~/.gemini/.agent/rules/` globally — instead, `deploy_LLM_contract.py`
installs a local plugin bundle at `~/.gemini/config/plugins/agent-governance/` plus a
1-line pointer inside `GEMINI.md`. Anything in `GEMINI.md` outside the
`<!-- BEGIN agent-governance -->` markers is never touched by install.

## Changing a rule

```bash
# edit AGENTS.core.md or rules/*.md, then audit & align rules/, skills/, hooks/, scripts/, traps/, and docs
python scripts/build_agents.py          # refuses if a file exceeds a host limit
python scripts/deploy_LLM_contract.py
git add -A && git commit -m "..." && git push
```

Then on the other machine: `git pull && python scripts/deploy_LLM_contract.py`.

Bump the version and add a row to `reference/revision_history.md` — including
**what failure the change answers**. A change with no answering failure can't be
evaluated. Before adding a rule, add a trap for it in `traps/` so you can tell
whether it worked.

## When a rule seems to be ignored

```bash
python scripts/deploy_LLM_contract.py --check       # did an installed copy drift?
python scripts/build_agents.py --check  # is the merged file stale?
python scripts/deploy_LLM_contract.py --doctor      # everything else
```

Then the quote test: ask the tool to quote rule **N11** verbatim. A loaded contract
can be quoted; a summarized one cannot. Use the newest rule — an older one can be
reconstructed from training and gives a false pass. In Claude Code, `/context` lists
what actually loaded under *Memory files*; in Antigravity, the Rules panel is under
the `…` menu → Customizations → Rules.

Full recovery procedure: `reference/runbook.md`.

## What is generated

`AGENTS.built.md` is built from `AGENTS.core.md` + `rules/*.md`. Never edit it. It's
committed so that `clone → install` works without remembering to build first;
`build_agents.py --check` catches it going stale.
