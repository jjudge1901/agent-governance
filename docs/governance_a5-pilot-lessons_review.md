---
project: governance
topic:   a5-pilot-lessons
type:    review
status:  active
version: "03"
created: 2026-12-07
updated: 2026-12-07
tool:    antigravity
r_id:    R3
---

# A5 Pilots #1–#2 — Lessons from Upgrading `party_game` and `learningtool`

## BLUF

The two-tool loop worked: Antigravity runs `/upgrade_project`, then Claude Code runs a read-only review. Both repos reached `0 FAIL, 0 WARN`. But **`0 FAIL` proves structure, not zero content loss.** The independent review found real problems the validator could not see: 28 untracked open audit items (5 of them security items), planned features described as if they were built, a wrong spec claim, and a `main` branch blocked by uncommitted edits.

There are **4 groups of fixes** to make in `agent-governance` before Pilot #3:

- **6 validator gaps** in `validate_pass.py` (V1–V6)
- **8 skill changes** in `/upgrade_project` (U1–U8)
- **4 Windows / worktree environment issues** (E1–E4)
- **1 process lesson:** keep the independent second-model review (P1)

**Sources and evidence levels**

- **[CC]**: Claude Code read-only reviews (`party_game/scratch/partygame_upgrade_review.md`, `learningtool/scratch/learningtool_upgrade_review.md`) plus this session's check of `skills/upgrade_project/SKILL.md`. Backed by commands and output in those files.
- **[AG]**: Antigravity's analysis of the 3 upgrade transcripts (`ffccd681`, `f2e8c269`, `6ba550c2`). **Not verified by Claude Code.** Re-check each one before acting on it.

---

## 1. Pilot status (checked 2026-12-07)

| Repo | Upgrade commit | Validators | Review fixes | On `main` and pushed? |
|---|---|---|---|---|
| `party_game` | `739ef74` | `0 FAIL, 0 WARN` (both checks) | `fbb12db`: carried the 28 open items to tasks; split the spec into shipped vs. planned | **Yes**. `main...origin/main`, clean |
| `learningtool` | `5a955bf` on `record_baseline_sha` | `0 FAIL, 0 WARN` on the branch; `npm test` 81/81 | In progress on the branch (latest `6b0af65`, `2929ec2`) | **No**. `main` is `[ahead 2]` with uncommitted edits that block a fast-forward merge |

[AG] reports that `learningtool` Run 1 (`f2e8c269`) was cancelled partway through a write. That left the uncommitted edits on `main` and forced a second run (`record_baseline_sha`).

---

## 2. Validator gaps (`scripts/validate_pass.py`)

| ID | Gap | Source | Effect | Suggested fix |
|---|---|---|---|---|
| **V1** | `--check-upgrade` misses open items in docs that were archived before the baseline | [CC] party_game H1/M4 | 28 `\| Open \|` rows were lost while the check passed. A `## Sources` citation counts as "preserved". | Scan `docs/archive/*.md` (skipping fenced code blocks): `FAIL` (or `WARN`) on `\| Open \|` table rows with an ID missing from `*_tasks.md`, and `WARN` on bare `- [ ]` lines so old templates or retired checklists do not cause false FAILs |
| **V2** | `_extract_backlog_bullets` reads the `YYYY-MM-DD` template line as a real item (`:1580-1588`) | [CC] party_game M5 | False FAIL on any repo whose root `backlog.md` keeps the template block | Skip fenced code blocks and placeholder dates |
| **V3** | `--check-project` flags a worktree's `.git` pointer file as a stray root file (`_is_allowed_root_file`, ~`:1088`) | [CC] learningtool M3 | The upgrade committed an `allowed_root_files: [".git"]` workaround | Accept a `.git` file that starts with `gitdir:`, then remove the allowlist entry from `learningtool` |
| **V4** | Link check does not decode `%5B`/`%5D` before checking the disk | [AG] learningtool Run 2; [CC] 2026-12-07: `validate_pass.py` has no `unquote` call | False FAIL on Next.js route links such as `%5BgoalId%5D/page.tsx` | URL-decode link targets before checking them |
| **V5** | No check for `status: active` on files in `docs/archive/` | [AG]; [CC] 2026-12-07: `validate_pass.py:1229` FAILs `superseded` docs in `docs/` but has no check for `active` docs in `docs/archive/` | An archived doc can still look current | WARN when an archived doc is not `status: superseded` |
| **V6** | Default diff mode warns `claim without evidence` when a line's only change is a link target | [AG] learningtool Run 1 | Noisy false WARNs | Ignore lines whose only change is a link target |

---

## 3. `/upgrade_project` skill changes (`skills/upgrade_project/SKILL.md`)

| ID | Change | Source | Where in the skill |
|---|---|---|---|
| **U1** | **Carry open items from archived docs.** Read `docs/archive/` and every doc about to be archived. Carry every `\| Open \|` row, `- [ ]` item and parked idea into `_tasks.md` under its original ID. Never mark a doc `superseded` while it still holds open items that are tracked nowhere else. Widen Output Rule 2 from "backlog item" to "any open item". | [CC] party_game H1; [AG] §3.3 | Stage 2.1 (~33), Stage 3.4 tasks bullet (~60), Output Rule 2 (~84) |
| **U2** | **The spec states only what is built.** Tag planned items `[Planned · Slice N]`, or keep them in `_plan.md`. Check every number and behavior against code or disk, never against comments. Before committing, sample about 10 claims against `file:line` using targeted search or short line ranges (not full-file dumps, so U2 does not fight U7) and list the results under `Verified`. | [CC] party_game M1/L1/L2, learningtool M1; [AG] §3.2 | Stage 3.4 spec bullet (~58), Stage 4 |
| **U3** | **Run on the main checkout, and record `baseline_sha` in the handoff.** If a worktree is used, merging into `main` is part of the skill and the handoff's next step. **Worktree guard [AG]:** if the chat is in a worktree and `[project-path]` points to `main`, stop and ask before touching files. | [CC] learningtool H1/M4; [AG] §4.1 | Stage 1.1 (~16-18), Stage 3.4 handoff bullet (~59) |
| **U4** | **Run the repo's own validators, not just its tests** (for example `validate_phase0.py`). | [CC] learningtool M2 | Stage 1.3 (~23-24), Stage 4.1 (~66-67) |
| **U5** | **On archived files, change only `status`.** Keep the original `updated` and `r_id`. Don't turn tables into bullets, which dropped the `Tool` column. | [CC] learningtool L4/L1; [AG] §3.4 | Stage 3.3, Stage 3.4 archive clause |
| **U6** | **Ask about pushing at the end.** Add an announced push step (N11). Today the skill only handles a missing remote. | [CC] party_game M3 | Stage 4.4 (~73-75) |
| **U7** | **Cut context use without weakening N10.** Never read the source of `validate_pass.py`; run it and read its output. Read each archived doc once in Stage 2 (to audit open items per U1), then do not re-read its full body in Stage 3 just to flip `status: active` → `superseded` (use `20_documents.md` §1's large-file range rule if needed). [AG] reports that all 3 runs read all 1,992 lines of `validate_pass.py`, and that the Compaction Guard hit `CRITICAL` (~550 KB) before Stage 3. `[DECISION NEEDED]` Confirm this wording keeps N10 intact; v02 settled it without asking the user. **Resolved 2026-12-07: user accepted this wording.** | [AG] §3.1 | Stage 1.2, Stage 3.3 |
| **U8** | **Keep script headers consistent with the spec.** The upgrade added a new Node version statement (`>=18 (or >=24)`) to the smoke script header, so the project now states its Node version 4 different ways. | [CC] party_game M2 | Stage 3.3 (`Expects:`/`Writes:` headers) |

---

## 4. Windows and worktree environment issues

| ID | Issue | Source | Where to fix it |
|---|---|---|---|
| **E1** | **Worktree chats edited the main repo.** `learningtool` Run 1 opened in a worktree but edited `~/.gemini/projects/learningtool` directly. Its cancelled write left `main` dirty. | [AG] §4.1; result confirmed by [CC] learningtool H1 | `hooks/session_start.py`: label worktree sessions (`worktree: <branch>` + main repo path); skill guard in U3 |
| **E2** | **The sandbox blocks the global validator and worktree git.** `validate_pass.py` failed with `[Errno 13]`, worktree git failed with `not a git repository: (NULL)`, and `git ls-remote` returned `403`, all until `BypassSandbox: true` was passed. | [AG] §4.2 | `skills/upgrade_project/SKILL.md` now (0 B added to `AGENTS.built.md`, which sits at `23,799 / 24,000 B`, and avoids a full contract version bump before Pilot #3); park the `rules/60_multi-agent.md` §7 rule edit for the next contract bump |
| **E3** | **`scratch/` doesn't cross worktrees.** The review file was written in the main repo's `scratch/`, so the worktree agent couldn't find it. | [AG] §4.3 | The A5 review loop: always give the main repo's absolute path for review files |
| **E4** | **CRLF checkouts break LF-only scripts.** `core.autocrlf=true` produced CRLF files in fresh worktrees, which broke `validate_phase0.py` (`startswith("---\n")`). [AG] also reports that `npm test` dirtied `data/supabase_migration_v1.sql`. | [CC] learningtool M2; [AG] §4.4 | Per-repo `.gitattributes` (`* text=auto eol=lf`), or make the scripts accept CRLF |

---

## 5. Process lessons

- **P1 · Keep the independent second-model review.** Every High finding came from the Claude Code review, not from the validator. [CC], [AG]
- **P2 · Review only after the upgrade is committed and `baseline_sha` is recorded.** The first `learningtool` review used a guessed baseline (`c36f759`) and had to be redone. [CC]
- **P3 · Validators and skills work in pairs.** The skill change stops the agent from making a mistake, and the validator check catches it if it still happens. Pairs: U1↔V1 and U3↔V3. The other items have no partner yet.

---

## 6. Recommended order

1. Log V1–V6, U1–U8 and E1–E4 as Parked Ideas in `docs/governance_tasks.md` (and commit this review doc): 1 commit.
2. Apply U1–U8 (plus the E2 `BypassSandbox` hint) to `skills/upgrade_project/SKILL.md`, then rebuild, deploy and run `--check`: 1 commit.
3. Fix V1–V5 together in `validate_pass.py` (V1/V3 pair with U1/U3; V2, V4, and V5 are 1–5 line fixes in the same file), with tests: 1 commit. Defer only V6 (link-only diff filtering). Write a failing test for each of V1–V5 before its fix; V4 and V5 start from [AG] evidence, so a test that will not fail means the gap is not real: drop it and say so.
4. Fix E1 in `hooks/session_start.py`: a separate concern. (Park the E2 `rules/60_multi-agent.md` §7 edit for the next contract version bump so `AGENTS.built.md` stays under `24,000 B`.)
5. Finish `learningtool`: clear the uncommitted edits on `main` (your decision: it's a destructive git step) and merge `record_baseline_sha`.
6. Run Pilot #3 (`agent-governance`) with the updated skill.

## Changelog

- 2026-12-07 · v01 · Created by merging Claude Code's pilot reviews with Antigravity's transcript analysis.
- 2026-12-07 · v02 · Antigravity (`R3`) folded in 5 review adjustments: tighten V1 against false FAILs, bundle cheap V2/V4/V5 fixes with V1/V3, keep U2's 10-claim check lightweight, resolve U7 without weakening N10, and route E2 to the skill instead of `rules/60_multi-agent.md` to protect the `24,000 B` budget.
- 2026-12-07 · v03 · Claude Code: added on-disk evidence for V4/V5, flagged U7's N10 wording as `[DECISION NEEDED]` for the user, and made Step 3 test-first for each fix. Verified the E2 budget claim (`AGENTS.built.md` = 23,799 B; `build_agents.py:27` limit `24_000`).
- 2026-12-07 · v03 · User accepted U7's N10 wording; resolution recorded beside the flag.
