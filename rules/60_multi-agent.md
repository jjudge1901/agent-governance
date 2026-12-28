# Multi-Agent & Multi-Machine Rules (v9.0)

## 1. Turn-1 (`R1`) Intake (REQUIRED)
Project work lives in `projects/<name>/`, never a session folder or workspace root (`agent-governance` is never default).
- **Inside a project folder (`SessionStart` or open workspace):** Show `<name>` and ask **"Quick chat, or continue working in `<name>`?"** (or enter directly if `R1` already names the project or a slash command). Stop via `[DECISION NEEDED]` if git is dirty (N1) or `[behind N]`.
- **Outside any project folder:** Make zero file reads and ask via `[DECISION NEEDED]` (§2): **A) Quick Chat** (no repo writes or `R##`), **B) Existing Project (`<name>`)**, or **C) New Project (`<name>`)** (`/create_project`).

## 2. Concurrency, Worktrees, & Reviews (REQUIRED)
- **One active writing chat per working tree.** Keep `docs/<prefix>_tasks.md` canonical on `main`; use side worktrees for isolated spikes only and merge/prune when done. (On Windows, worktree sandboxes block `git` with `not a git repository: (NULL)` — use `BypassSandbox: true` for git/validator commands.)
- **Review = report, not edit:** Never edit files you do not own during a review (exception: `@agent` replies under `@me:`). Commit before switching tools. After context compaction, re-read `docs/<prefix>_tasks.md` before editing.

## 3. Two Machines & Windows Git Writes (REQUIRED)
Only committed **and** pushed work crosses machines. Leave: commit, push. Arrive: `git fetch` + `git pull --rebase`.
- **Windows git writes:** Run unchained, prefix-matchable `git add <files>`, `git commit -m "..."`, `git push origin main` with `BypassSandbox: true` when sandbox blocks `.git/index.lock`.
