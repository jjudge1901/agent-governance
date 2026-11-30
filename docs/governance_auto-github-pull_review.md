---
project: governance
topic:   auto-github-pull
type:    review
status:  active
version: "01"
created: 2026-11-30
updated: 2026-11-30
tool:    antigravity
r_id:    R4
---

# Automatic GitHub Check & Safe `git pull` — AAR Review & PC 2 Pickup

## 1. Header & Scope

- **Review date:** `2026-11-30`
- **Parent chat:** `ab78ebe2-c768-4852-97ed-6f06306d0631` (`agent-governance`)
- **AAR chat:** `81f97bf7-731e-495f-8856-6223b32df2eb`
- **Cutoff:** `R26` · `03b49ab` (post-merge baseline verified clean at `cfb0995`)
- **Mode:** `deep`
- **User focus:** *"is there a way to automatically check github and git pull as needed"* (paused before implementation to pick up on PC 2)
- **Record coverage:**
  - **Inspected (`OBSERVED`):** Parent `transcript.jsonl` (`step_index` `0`–`25`, `400`–`516`), `docs/governance_handoff.md`, `docs/governance_artifacts_index.md`, `backlog.md`, `docs/governance_git-conflicts_review.md` (`c476e7b`), `docs/governance_v8-2-slim-down_plan.md`, `scripts/deploy_LLM_contract.py`, Antigravity built-in docs (`agy-customizations/docs/hooks.md`, `agy-customizations/docs/plugins.md`, `automation/SKILL.md`), and live `git status -sb` / `git log`.
  - **Unverified (`UNVERIFIED`):** Whether Antigravity `SessionStart` plugin hooks (`hooks.json`) have direct network and `.git/` write access on Windows outside the agent's command sandbox; whether Claude Code is also used on PC 2 for this workflow.

---

## 2. Objective & Baseline

- **Objective:** Answer whether Antigravity (or Windows) can automatically check GitHub and safely run `git pull` without causing merge conflicts or losing local work, explain why a two-machine conflict recurred immediately after `docs/governance_git-conflicts_review.md`, and stage concrete options ready for PC 2 pickup.
- **Explicit safety rule:** Automatic pulling must **only** run `git pull --ff-only` when the local repo has **zero uncommitted changes** and **zero unpushed commits** (`ahead == 0`, `behind > 0`). If local work exists while GitHub is ahead, automation must **never** pull or merge — it stops and warns the user.

---

## 3. Evidence & Timeline Spine (`E1`–`E6`, `T1`–`T4`)

| ID | Tag | Locator | Event / Evidence |
|:---|:---|:---|:---|
| `E1` / `T1` | `OBSERVED` | `ab78ebe2` `step_index:400-406` (`2026-11-30 00:31`) | Checking Contract v8.2 on PC 1 showed `main...origin/main [ahead 3]` and no `docs/governance_v8-2-slim-down_plan.md` locally. |
| `E2` / `T2` | `OBSERVED` | `ab78ebe2` `step_index:424-431` (`2026-11-30 00:36`) | Live `git ls-remote origin` confirmed GitHub `main` was still at `2fa9e38` (Nov 24). The first sandboxed attempt failed with `getaddrinfo() thread failed to start` and required `BypassSandbox: true`. |
| `E3` / `T3` | `OBSERVED` | `ab78ebe2` `step_index:442-454` (`2026-11-30 00:55-00:57`) | Nineteen minutes later, `git push origin main` was rejected (`! [rejected] main -> main (fetch first)`). Sandboxed `git fetch origin` failed with `error: cannot open '.git/FETCH_HEAD': Permission denied`; outside the sandbox it fetched 4 new Machine #2 commits (`cabacd0..c476e7b`), including `docs/governance_v8-2-slim-down_plan.md` and `docs/governance_git-conflicts_review.md`. |
| `E4` / `T4` | `OBSERVED` | `ab78ebe2` `step_index:480` (`2026-11-30 01:03`) | Merging `origin/main` conflicted in `docs/governance_artifacts_index.md` and `docs/governance_handoff.md` (resolved and pushed cleanly at `cfb0995` by `01:08`). |
| `E5` | `OBSERVED` | `docs/governance_git-conflicts_review.md:60-81` (`c476e7b`) | Prior AAR (`F2` / `A1`) staged `git status --short -b` for startup plus manual `git fetch` + `git pull --rebase` when switching machines, but `git status --short -b` only reads the cached local `origin/main` ref and never contacts GitHub on its own. |
| `E6` | `OBSERVED` | `agy-customizations/docs/hooks.md:71,129,269-294`, `plugins.md:19,59-70`, `scripts/deploy_LLM_contract.py:40,162-169` | Antigravity plugins support a `SessionStart` command hook in `<plugin_dir>/hooks.json` (run once per new chat via `cmd /c` on Windows, able to inject a `systemMessage` and visible `metadata.user_markdown` notice), and `deploy_LLM_contract.py` already deploys `~/.gemini/config/plugins/agent-governance/` across machines. |

---

## 4. Findings (`F1`–`F3`)

### `F1` (`Improve` · `OBSERVED` · `E1`, `E3`, `E4`, `E5`) — `git status --short -b` Alone Cannot Detect Fresh GitHub Commits
- **Expected vs. Actual:** Expected the staged Contract v8.2 startup check (`git status --short -b`) to warn whenever another PC pushed to GitHub; actual behavior only inspects the stale local `origin/main` tracking ref until `git fetch` runs.
- **Causal contributors:** `Verification` (no automatic `git fetch` step refreshes remote tracking refs before startup checks).

### `F2` (`Improve` · `OBSERVED` · `E2`, `E3`) — Windows Command Sandbox Blocks In-Chat `git fetch`
- **Expected vs. Actual:** Expected agents to run read-only `git fetch` cleanly inside a chat turn; actual sandboxed commands fail with `getaddrinfo() thread failed to start` (network blocked) and `cannot open '.git/FETCH_HEAD': Permission denied` (`.git/` lock blocked), forcing extra retries and approval prompts.
- **Causal contributors:** `External constraint` (Antigravity Windows command sandbox).

### `F3` (`Sustain` / Capability · `OBSERVED` + `UNVERIFIED` test · `E6`) — Native Plugin `SessionStart` Hooks & OS Background Sync Can Automate Safe Fetch/Pull
- **Capability:** Antigravity's plugin system (`~/.gemini/config/plugins/agent-governance/hooks.json`) supports `SessionStart` hooks that run once when a new chat starts, and Windows Task Scheduler can sync `~/.gemini/projects/*` in the background outside Antigravity.
- **Required check before implementation (`UNVERIFIED`):** Confirm with a 1-minute live test on PC 2 that an Antigravity `SessionStart` hook script runs with GitHub network access and `.git/` write permission on Windows without sandbox prompts.

---

## 5. Open Decision for PC 2 Pickup

### [DECISION NEEDED] Which automatic GitHub check and safe `git pull` approach should we build?
- **A) (Recommended) Antigravity startup hook inside the `agent-governance` plugin —** Bundle a `SessionStart` hook (`~/.gemini/config/plugins/agent-governance/hooks.json`, deployed to both PCs by `scripts/deploy_LLM_contract.py`). When a new chat opens in any git repo with an `origin` remote, it runs `git fetch origin --quiet` once:
  - Clean local tree + `ahead == 0` + `behind > 0` → automatically runs `git pull --ff-only` and prints a 1-line notice (plus a reminder to run `deploy_LLM_contract.py` if `agent-governance` updated rules/skills).
  - Dirty tree or `ahead > 0` while `behind > 0` → **never pulls**; injects an immediate warning at the top of the chat before work begins.
  - Up to date (`behind == 0`) → silent.
  *(First step: run a 1-minute smoke test confirming `SessionStart` hooks can reach GitHub and update `.git/FETCH_HEAD` on Windows without sandbox prompts.)*
- **B) Windows background sync script (Task Scheduler across `~/.gemini/projects/*`) + `git status --short -b` —** Silent Windows script at sign-in/wake and every 10–15 minutes that runs `git fetch` and safe `git pull --ff-only` on clean repos. Adds 0 seconds to chat startup and covers Antigravity, Claude Code, and Codex, though commits pushed seconds earlier between scheduled runs wait for the next cycle.
- **C) Both A and B —** Windows background sync keeps every repo fresh between sessions (fast startup), while the Antigravity `SessionStart` hook catches just-pushed commits and displays an in-chat divergence warning.
- **D) In-chat agent rule only (no hooks or Windows tasks) —** Add `git fetch` + `git status --short -b` to the Contract v8.2 startup checklist and allowlist `git fetch` / `git pull --ff-only` in Antigravity (still subject to Windows sandbox retries unless allowed outside the sandbox).
- **E) Other:** ________________________________________

---

## 6. Action & Derivative Register (`A1`–`A4`, `D1`–`D3`)

| Action | Finding | Derivative Target (`D#`) | Exact Change | Verification Command | Status |
|:---|:---|:---|:---|:---|:---|
| `A1` (record) | `F1`–`F3` | `D1`: `docs/governance_auto-github-pull_review.md` | Create AAR review capturing `E1`–`E6`, `F1`–`F3`, and Options `A`–`E` for PC 2 pickup | `python scripts/validate_pass.py` | `implemented` |
| `A2` (register) | `F1`–`F3` | `D2`: `docs/governance_artifacts_index.md` | Bump `v32` → `v33` and register `docs/governance_auto-github-pull_review.md` | `python scripts/validate_pass.py` | `implemented` |
| `A3` (backlog) | `F1`–`F3` | `D3`: `backlog.md` | Add dated `Feature` entry linking this review under `## Subjects no rule covers` | `python scripts/validate_pass.py` | `implemented` |
| `A4` (implement) | `F1`–`F3` | Pending user choice (`A`/`B`/`C`/`D`) on PC 2 | Smoke-test `SessionStart` hook on Windows and implement chosen safe auto-fetch/pull mechanism | Live `SessionStart` test + `deploy_LLM_contract.py --check` | `proposed` |

---

## 7. Review-of-Review & Next Check (PC 2 Pickup)

- **Did this AAR answer the user's question?** Yes — confirmed automatic GitHub checks and safe `--ff-only` pulls are feasible via Antigravity `SessionStart` plugin hooks and/or Windows Task Scheduler, identified why `git status --short -b` alone missed the `2026-11-30` commits, and preserved every option in Git for PC 2.
- **First steps on PC 2:**
  1. Run `git pull && python scripts/deploy_LLM_contract.py && python scripts/deploy_LLM_contract.py --check`.
  2. Read `docs/governance_auto-github-pull_review.md` §5 and pick Option **A**, **B**, **C**, or **D**.
  3. If picking **A** or **C**, run a 1-minute live `SessionStart` smoke test verifying GitHub network + `.git/FETCH_HEAD` access from `plugins/agent-governance/hooks.json` before rolling out across both PCs.

---

## Revision history

| Version | Date | Tool | R## | Change |
|---|---|---|---|---|
| 01 | 2026-11-30 | antigravity | R4 | Created — AAR review of automatic GitHub fetch and safe `--ff-only` `git pull` options (`E1`–`E6`, `F1`–`F3`, Options `A`–`E`) staged for PC 2 pickup |
