---
project: governance
topic:   git-conflicts
type:    review
status:  active
version: "01"
created: 2026-11-30
updated: 2026-11-30
tool:    antigravity
r_id:    R7
---

# Daily Git Conflicts & Dirty-Tree Stops — Deep AAR Review

## 1. Header & Scope

- **Review date:** `2026-11-30` (launched `2026-11-24 14:42`, concluded `2026-11-30`)
- **Parent chat:** `621b458b-204e-46be-aebd-cd53b1010cba` (`agent-governance`)
- **Cutoff:** `R9` · `1360cf0`
- **Mode:** `deep`
- **User focus:** *"why am i getting commit merge and tree issues i feel like these were rare but now they are every day"* / *"it seems to me that im getting more git conflicts then ever before. I want to understand why and how to mitigate these"*
- **Record coverage:**
  - **Inspected (`OBSERVED`):** Parent `transcript.jsonl` (`228` lines), `docs/governance_handoff.md`, `docs/governance_artifacts_index.md`, `backlog.md`, `rules/60_multi-agent.md`, `git log --graph --all`, `git reflog`, `git status --short -b`, `git diff`, and `.git/MERGE_MSG`.
  - **Unavailable / unscanned (`UNKNOWN`):** Unrelated `antigravity/brain/<id>/` folders outside `621b458b` and `033d1ea1`, and other repositories under `~/.gemini/projects/` blocked by the workspace sandbox.

---

## 2. Objective & Baseline

- **Objective:** Explain with direct repository evidence why commit, merge-conflict, and dirty-tree (`N1`) interruptions shifted from rare to daily, and define concrete mitigations that reduce conflict frequency without weakening `N1`–`N11` protections.
- **Explicit criteria:**
  1. Ground every causal claim in `OBSERVED` log/git evidence (`N4`, `N7`).
  2. Never modify live Contract `v8.1` rules during the AAR (`AGENTS.core.md` §4); stage rule changes cleanly for Contract `v8.2`.
  3. Never overwrite `## Current State` in `docs/governance_handoff.md` (`skills/aar/SKILL.md` Pass 4).

---

## 3. Evidence & Timeline Spine (`E1`–`E8`, `T1`–`T6`)

| ID | Tag | Locator | Event / Evidence |
|:---|:---|:---|:---|
| `E1` / `T1` | `OBSERVED` | `transcript.jsonl` `step_index:72-75` (`2026-11-24 11:29`) | While Window 1 (`621b458b`) ran `R3` to draft `v8.2`, a second Antigravity window modified `skills/ambition_upgrade/SKILL.md` in the same working tree (`mtime: 11:29:38`). |
| `E2` / `T2` | `OBSERVED` | `transcript.jsonl` `step_index:112,118,162,167` (`2026-11-24 12:52–14:23`) | Window 2 staged 8 files (`172` insertions, `101` deletions) for `1360cf0`, overwriting Window 1's uncommitted `R3` rows in `docs/governance_artifacts_index.md` and `docs/governance_handoff.md` and forcing an `N1` stop at `R6` (unstaged `R7` rows were reset again before `14:23`). |
| `E3` / `T3` | `OBSERVED` | `transcript.jsonl` `step_index:182-192` (`2026-11-24 14:38`) | While Window 1 was mid-edit in `R9`, Window 2 ran `git merge origin/main`, injecting `<<<<<<< HEAD` conflict markers into `docs/governance_artifacts_index.md` mid-edit and leaving 9 conflicted (`UU`/`DU`) files. |
| `E4` / `T4` | `OBSERVED` | `git log --graph --all -n 15` & `git status --short -b` (`2026-11-24 14:46`) | Machine #1 (`jjudge1901`) pushed 4 commits (`b834444`..`812426c`, `Nov 13–16`) while Machine #2 (`Jeff Judge`) made 2 commits (`1a65bce` on `Nov 17`, `1360cf0` on `Nov 24`) on top of `ddde14f` (`Nov 11`) without pulling first (`main...origin/main [ahead 2, behind 4]`). |
| `E5` | `OBSERVED` | `.git/MERGE_MSG` & `git status --short` (`2026-11-24 14:45`) | Eight conflicted files (`UU`/`DU`): `AGENTS.md`, `docs/governance_artifacts_index.md`, `docs/governance_handoff.md`, `scripts/governance_scripts_index.md`, `skills/ambition_upgrade/SKILL.md`, `skills/create_project/SKILL.md`, `skills/handoff/SKILL.md`, and `skills/kickoff_eng_review/SKILL.md`. Four of the eight were shared generated/bookkeeping magnet files. |
| `E6` / `T5` | `OBSERVED` | `transcript.jsonl` `step_index:133` & `2026-11-24 14:45` live status | Windows command sandbox blocked `git add` with `fatal: Unable to create '.../.git/index.lock': Permission denied`. At `14:45`, Window 2 had already removed all `<<<<<<<` markers on disk (`R11`, `14:41`), yet `.git/index` still showed 8 unmerged (`UU`/`DU`) entries until staging/committing ran outside the sandbox. |
| `E7` | `OBSERVED` | `backlog.md:45` (`2026-09-04`) | Prior concurrency entry (*"Three tools, one repo, no rule for two tools touching the same project"*) was logged on `2026-09-04` and never converted into a rule or check (**Definition gap**). |
| `E8` / `T6` | `OBSERVED` | `git status --short -b` (`2026-11-30 00:40–00:47`) | During this AAR's own Pass 4 commit sequence, a separate open window pushed `cabacd0`, updated `docs/governance_artifacts_index.md` (`v30`) and `docs/governance_handoff.md`, and committed/pushed `09fddc1` in the same 5-minute window — reproducing `F1` live while `N1` checks prevented silent overwrites. |

---

## 4. Findings (`F1`–`F4`)

### `F1` (`Improve` · `OBSERVED` · `E1`, `E2`, `E3`, `E7`, `E8`) — Parallel Chat Windows Editing One Working Tree
- **Expected vs. Actual:** Expected independent chat windows in Antigravity to make parallel progress safely; actual behavior caused 4 collisions in 4 hours on `2026-11-24` (overwritten index/handoff rows and mid-edit merge conflict markers) and a live race on `2026-11-30`.
- **Causal contributors:** `Coordination` (shared disk working tree with no concurrency rule) + `Definition gap` (`backlog.md:45` never became a rule).
- **Mental model alignment:** Antigravity makes opening 2–3 chats in one repo effortless, while Git assumes one writer per working tree.

### `F2` (`Improve` · `OBSERVED` · `E4`) — Unpulled Cross-Machine Divergence Masked by `git status --short`
- **Expected vs. Actual:** Expected Project Mode startup checks (`rules/60_multi-agent.md` §1) to warn if the repo was out of sync before starting work; actual startup ran `git status --short`, which only inspects local disk and reported "clean" for 8 days while `origin/main` was 4 commits ahead (`[ahead 2, behind 4]`).
- **Causal contributors:** `Perception` + `Verification` (**Verification gap**: no `--branch` or `git fetch` check at startup).
- **Mental model alignment:** Operator assumed a clean `N1` check meant the repo was ready to commit on; `git status --short` only proves the local working tree matches local `HEAD`.

### `F3` (`Improve` · `OBSERVED` · `E5`) — Four Shared "Conflict-Magnet" Files Touched on the Same Lines
- **Expected vs. Actual:** Expected unrelated tasks (mockup rules/`eng_review` vs. plugin `always_on`/router notes) to merge cleanly; actual merge conflicted in 8 files, including 4 shared generated/bookkeeping files (`AGENTS.md`, `docs/governance_handoff.md`, `docs/governance_artifacts_index.md`, `scripts/governance_scripts_index.md`) edited on identical frontmatter, self-row, and bottom-append lines.
- **Causal contributors:** `Decision` (Contract `v8.0` centralized continuity into single files and `6c0cc80` tightened `N1` stops without relaxing routine index bumps or un-tracking repo-root generated `AGENTS.md`).
- **Mental model alignment:** Bookkeeping updates feel small per turn, so their multiplicative conflict cost across machines and parallel windows was invisible until two streams merged.

### `F4` (`Improve` · `OBSERVED` · `E6`) — Windows Sandbox `.git/index.lock` Blocks Strand Dirty Trees
- **Expected vs. Actual:** Expected agents to finish `git add` / `git commit` cleanly at the end of a run; actual sandboxed commands failed with `Permission denied` on `.git/index.lock`, leaving completed edits and resolved conflict files stranded uncommitted on disk to trip `N1` stops on the next turn.
- **Causal contributors:** `External constraint` (Antigravity Windows command sandbox blocks `.git/` lock writes) + `Execution` (no explicit `BypassSandbox: true` git-write convention in `60_multi-agent.md`).

---

## 5. Staged Contract `v8.2` Mitigation Proposals (`NOT APPLIED` — `AGENTS.core.md` §4)

Zero live contract files (`AGENTS.core.md`, `rules/*.md`, `AGENTS.md`) were edited in this AAR. Stage the four compact additions below into the upcoming Contract `v8.2` rollout alongside `docs/governance_v8-2-slim-down_plan.md`:

1. **`A1` — Remote-Behind Startup Check (`rules/60_multi-agent.md` §1 & §8):**
   - Replace bare `git status --short` at Project Mode entry with `git status --short -b` (shows `[behind N]` immediately when remote tracking refs are updated) and add an arrival habit in §8: run `git fetch` + `git pull --rebase` when switching machines so stale local commits never fork `main`.
2. **`A2` — Single-Writer Concurrency Rule (`rules/60_multi-agent.md` §2, closing `backlog.md:45`):**
   - Add: *"One active writing chat per working tree at a time. To run two writing tasks in parallel on the same repository, isolate the second task in a separate `git worktree` (or Antigravity `workspace: \"share\"` / `\"branch\"`). Read-only review chats wait until active merges or commits finish before writing."*
3. **`A3` — Reduce Conflict-Magnet Churn (`rules/30_artifacts.md` §4 & `scripts/build_agents.py`):**
   - Pair `docs/governance_v8-2-slim-down_plan.md` Change A (removing repo-root generated `AGENTS.md` in favor of `AGENTS.built.md`) with updating `docs/{project}_artifacts_index.md` and `scripts/{project}_scripts_index.md` only when an artifact/script is **created, renamed, or changes status** (skipping frontmatter version bumps on routine draft revisions, matching `docs/{project}_handoff.md`).
4. **`A4` — Prefix-Matchable Git Writes Outside Sandbox (`rules/60_multi-agent.md`):**
   - Document that `git add`, `git commit`, `git merge`, and `git push` on Windows require `BypassSandbox: true` (after sandbox `.git/index.lock` blocks) using clean, unchained commands (`git add <files>`, `git commit -m "..."`, `git push origin main`) so Antigravity's command allowlist prefix-matches cleanly and leaves zero half-staged dirty trees behind.

---

## 6. Action & Derivative Register (`A1`–`A4`, `D1`–`D4`)

| Action | Finding | Derivative Target (`D#`) | Exact Change | Verification Command | Status |
|:---|:---|:---|:---|:---|:---|
| `A1`–`A4` (record) | `F1`–`F4` | `D1`: `docs/governance_git-conflicts_review.md` | Create formal deep AAR review with `E1`–`E8`, `F1`–`F4`, and staged `v8.2` diffs | `python scripts/validate_pass.py docs/governance_git-conflicts_review.md` | `implemented` |
| `A1`–`A4` (register) | `F1`–`F4` | `D2`: `docs/governance_artifacts_index.md` | Bump `v30` → `v31` and register `docs/governance_git-conflicts_review.md` | `python scripts/validate_pass.py` | `implemented` |
| `A1`–`A4` (decision) | `F1`–`F4` | `D3`: `docs/governance_handoff.md` | Append 1 `R7 (AAR)` line under `## Locked Decisions` (zero edits to `## Current State`) | `python scripts/validate_pass.py` | `implemented` |
| `A1`–`A4` (backlog) | `F1`–`F4` | `D4`: `backlog.md` | Append 1 dated `Feature` entry linking `docs/governance_git-conflicts_review.md` to `backlog.md:45` and Contract `v8.2` | `python scripts/validate_pass.py` | `implemented` |

---

## 7. Review-of-Review & Next Check

- **Did this AAR answer the user's question?** Yes — all four compounding causes of daily git conflicts and dirty-tree stops are grounded in `OBSERVED` evidence (`E1`–`E8`), including a live recurrence during Pass 4 (`E8`), with zero manufactured introspection.
- **Next verification check:** When applying Contract `v8.2`, fold `A1`–`A4` into `rules/60_multi-agent.md`, `rules/30_artifacts.md`, and `scripts/build_agents.py`, then confirm `python scripts/validate_pass.py`, `python scripts/build_agents.py --check`, `python -m unittest discover -s tests -v`, and `python scripts/deploy_LLM_contract.py --check` all pass before testing a fresh two-machine pull + single-writer commit cycle.

---

## Revision history

| Version | Date | Tool | R## | Change |
|---|---|---|---|---|
| 01 | 2026-11-30 | antigravity | R7 | Created — deep AAR review of daily git conflicts, merge collisions, and dirty-tree stops (`E1`–`E8`, `F1`–`F4`) with staged Contract `v8.2` mitigations (`A1`–`A4`) |
