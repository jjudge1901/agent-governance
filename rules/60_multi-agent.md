# Multi-Agent and Multi-Machine Rules

Contract v8.4.3 · loads always · assumes `AGENTS.core.md`. Antigravity & Claude Code share local disk; Cowork is cloud-only.

## 1. Where work lives & Turn-1 (`R1`) intake (REQUIRED)
Project work lives in `projects/<name>/`, never a session folder or workspace root (`agent-governance` is the rule library, never default).
- **Inside a project folder (detected by `SessionStart` hook or open workspace):** Never ask *"which project?"* — show the detected project name and ask **"Quick chat, or continue working in `<name>`?"** (or enter directly if `R1` already names the project or a slash command). Check `git status --short -b`, `Current State`, active `docs/<name>_tasks.md`, and the last 10 active (non-`[SUPERSEDED]`) decisions/corrections (stop via `[DECISION NEEDED]` if dirty per N1 or `[behind N]`).
- **Outside any project folder:** Make zero file reads and ask via `[DECISION NEEDED]` (§2):
  - **A) Quick/General Chat** (direct answer; no repo writes, handoff reads, or `R##`).
  - **B) Existing Project (`<name>`)** (`/upgrade_project` if `.git/` or continuity trio missing).
  - **C) New Project (`<name>`)** (`/create_project <name>`).

## 2. Single-writer concurrency & tool switches (REQUIRED)
- **One active writing chat per working tree.** Isolate parallel writing tasks in a separate `git worktree` (or Antigravity `workspace: "share"` / `"branch"`). Read-only reviews wait until active merges/commits finish before writing.
- **Commit before switching tools** so the next tool diffs a clean state.

## 3–4. Reviews & ownership (REQUIRED)
- **Review = report, not edit:** Never edit, append flags, or drive-by fix files you do not own (exception: `@agent` replies under `@me:`, `20_documents.md` §5).
- **Ownership:** Whoever started a file keeps editing it unless overridden; shared continuity files (`_handoff.md`, `*_tasks.md`, plus legacy `_artifacts_index.md` / `backlog.md` if present) are updated by the active tool.

## 5. Cowork & live rule deployment (REQUIRED)
- **Cowork:** Writes only to `~/Documents/cowork_inbox/drafts/`; unauthoritative until verified by a shell-capable tool (`docs/governance_tool-workflow_spec.md` §7).
- **5a · Live rules:** After any contract edit, audit and align `rules/`, `skills/`, `hooks/`, `scripts/`, `traps/`, and docs, then run `build_agents.py`, `deploy_LLM_contract.py`, and `deploy_LLM_contract.py --check` until all installed copies match.

## 6. Sessions & handoffs (REQUIRED)
- **One task per session:** After truncation/summarisation, re-read `AGENTS.md` (or `AGENTS.core.md`) and `docs/<project>_handoff.md` before editing.
- **Handoff (`/handoff`):** Update `_handoff.md` (`30_artifacts.md` §5) before ending, hitting a 3-strike blocker, switching tools, or leaving a machine.

## 7. Two machines & Windows git writes (REQUIRED)
Only committed **and** pushed work crosses machines (git remote required; no branches/PRs for single-operator work).
- **Leave:** commit, `/handoff`, push. **Arrive:** `git fetch` + `git pull --rebase`, read `_handoff.md`, work. **New PC:** clone `agent-governance` + `python scripts/deploy_LLM_contract.py`.
- **Windows `.git/index.lock` blocks:** Run unchained, prefix-matchable `git add <files>`, `git commit -m "..."`, `git push origin main` with `BypassSandbox: true` so zero half-staged dirty trees remain.
- **Windows TLS proxy (`SEC_E_UNTRUSTED_ROOT`):** Antigravity's Windows runner (`exebox`) injects `GIT_SSL_CAINFO`, which Git's default `http.sslbackend=schannel` ignores unless `git config --global http.schannelUseSSLCAInfo true` is set (never use `http.sslVerify=false`).

---

<!-- operator-only -->
## 8. For the operator — what to say

These stay in `rules/60_multi-agent.md` for reference and are stripped from `AGENTS.built.md` by `build_agents.py`.

- **Start on an existing project (from `~/.gemini`):** *"Work on `~/.gemini/projects/<name>/`. Read `docs/<prefix>_handoff.md` and run `git status --short -b` first."* (If not yet on v8.4.3 standard, run `/upgrade_project`.)
- **Start a new project:** *"Run `/create_project <name>` to scaffold `~/.gemini/projects/<name>/` (`40_workspace.md` §1)."* Then add a remote: `gh repo create <name> --private --source=. --remote=origin --push`.
- **Fresh session:** Start a new chat when switching tasks or when a tool forgets a rule (context compacted).
- **Rule change:** *"Rebuild and deploy, then show `--check` output."*
- **End / switch:** *"Commit, write handoff, push."*
- **Self-check:** `.git/` + remote exist? Last session committed + pushed + handed off? Work in `projects/<name>/` (not session folder)?
<!-- /operator-only -->
