---
project: governance
topic:   project-upgrade-gaps
type:    review
status:  active
version: "01"
created: 2026-12-06
updated: 2026-12-06
tool:    claude-code
r_id:    R2
---

# governance — Project Upgrade Gap Review (Claude Code, R2)

Independent, read-only gap review run in Claude Code on 2026-12-06 against `agent-governance` at `437cc94`. Saved verbatim (original prompt + R2 response) for Antigravity, with relative Markdown link targets normalized to `../...#L...` on promotion into `docs/`.

---

## Original Prompt (verbatim)

Run an independent, strictly READ-ONLY gap review of `~/.gemini/projects/agent-governance/` (do NOT edit, create, move, or commit any files — report in chat only per `rules/60_multi-agent.md` §3; never read or echo `.env` or secret files per `10_execution.md` §5).

### Target Outcome to Test Against
When I upgrade or retrofit ANY existing project under `~/.gemini/projects/*` to the current `agent-governance` standard, the finished repo should have **zero practical difference** from a project created under the current contract and worked on cleanly from start to finish.

Specifically, an upgrade must NOT just drop empty folders or blank starter templates next to legacy files. It must **read through existing project docs, implementation/project plans, phase specs, notes, handoffs, backlogs, and source code** to **create, consolidate, or update** the canonical documents defined by the contract — for example, reviewing scattered implementation or project plans (plus existing code/files) to synthesize an accurate master Project Spec, consolidating task/backlog and handoff history without losing decisions, and organizing or archiving superseded docs cleanly.

### How to Audit (Evidence-First, No Guessing)
1. Read `AGENTS.core.md`, `rules/*.md`, all skills in `skills/*/SKILL.md`, `hooks/*`, `scripts/*`, and `tests/*` in `~/.gemini/projects/agent-governance/`.
2. Sample the actual directory structures, filenames, and doc headers (read-only, skipping secrets/credentials) across real sibling projects in `~/.gemini/projects/*` — including code apps, doc/ops folders, non-git folders, and multi-phase projects — so you test the contract against real existing repos rather than hypothetical ones.

### What to Deliver
1. **Ranked Gaps & Failure Modes (`High / Medium / Low`):** Every place where the current contract rules, skills, hooks, or scripts fall short, contradict each other, fail silently, risk git/data/secret mistakes, or leave legacy docs un-consolidated when upgrading a real project — citing exact `file:line` and concrete examples from `~/.gemini/projects/*`.
2. **Document Lifecycle Audit:** Specifically evaluate how the contract and skills define, name, create, link, and consolidate a project's canonical documents (master project spec vs. feature/implementation plans, living task board, handoff, and retired/superseded docs).
3. **Verification Audit (`N4`):** Evaluate whether current tooling can objectively prove that a new or upgraded project actually meets the contract, and what is missing if not.
4. **Independent Architecture Proposal (`rules/70_coding.md`):** Propose the smallest, cleanest set of changes — separating what belongs in deterministic Python-stdlib scripts, hooks, contract rules, and skills — and call out anything we should avoid over-engineering.

---

## R2 Response (verbatim)

I made no changes. Getting to "an upgraded repo is indistinguishable from a new one" is blocked by five High gaps. Three come first:

- **The new validator is unreachable** from the command path that rules and skills use, in 6 of 7 projects.
- **`/create_project` still produces repos that fail that validator.**
- **The automatic passive retrofit is still wired into `/handoff`.**

The validator is a solid structure check, but nothing proves an upgrade kept the content. None of the 7 repos on this PC passes today, including `agent-governance` itself. Your planned A4 (split `/create_project` into new-only plus `/upgrade_project`) is the right container for the fixes; the proposal at the end says what belongs in it and what to leave out.

**Scope:** I read the full text of `AGENTS.core.md`, `rules/10`, `20`, `30`, `40` and `60`, `skills/create_project`, `handoff`, `eng_review` and `build_slice`, both hooks, `hooks.json`, all 1,537 lines of `validate_pass.py`, and the project's handoff and task board. I searched the other 6 skills and the deploy script but did not read them in full, and did not read `traps/`, `what_changed.py` or `build_agents.py`. Only 7 of the ~14 projects are on this PC, all of them git repos, so I could not sample a non-git folder (the 9 named in `governance_tasks.md:89` are on the other machine).

## 1. Ranked gaps and failure modes

### High

**H1. Real projects never run the validator.**
- Every check command uses the repo-relative path `python scripts/validate_pass.py`: [10_execution.md:23](../rules/10_execution.md#L23), [40_workspace.md:20](../rules/40_workspace.md#L20), [handoff SKILL.md:83](../skills/handoff/SKILL.md#L83), [build_slice SKILL.md:31](../skills/build_slice/SKILL.md#L31).
- Only `agent-governance` has that file; the other 6 repos do not (checked with `ls`). The skills add "(if present)", so the check is skipped silently.
- The global copy at `~/.gemini/scripts/validate_pass.py` is identical to the repo copy, but no rule or skill points to it. The N4 after-edit check never runs where the real work happens.

**H2. `/create_project` builds repos that fail `--check-project`.** The skill and the validator now hold two template sets that have already drifted apart. I compared the code; I did not run the skill.

| `/create_project` writes | Validator requires | Result |
|---|---|---|
| `.gitignore` without `*.env` and `!.env.example` ([create_project:61-80](../skills/create_project/SKILL.md#L61)) | [validate_pass.py:114-117](../scripts/validate_pass.py#L114) | FAIL |
| `spec: none` in the task board ([create_project:123](../skills/create_project/SKILL.md#L123)) | [validate_pass.py:1221](../scripts/validate_pass.py#L1221) | FAIL |
| No `_spec.md` | [validate_pass.py:1171](../scripts/validate_pass.py#L1171) | FAIL |

In Retrofit Mode it also runs `git add .` ([create_project:145](../skills/create_project/SKILL.md#L145)) on an existing folder without the secret scan that `--init` runs. That can commit secrets.

**H3. The passive "blank files next to legacy files" retrofit still runs automatically.**
- [handoff SKILL.md:22](../skills/handoff/SKILL.md#L22) calls Retrofit Mode whenever `_tasks.md` is missing. Retrofit then creates a blank board "alongside" the legacy files ([create_project:138](../skills/create_project/SKILL.md#L138)).
- On this PC that means:
  - `NVX` would gain a 5th, blank board next to its 4 legacy `*_tasks.md` files.
  - `PC_help` and `resume builder` would get blank boards while their root `backlog.md` stays untriaged.
- `/create_project` is auto-invocable. [session_start.py:98-106](../hooks/session_start.py#L98) now injects "Missing continuity file(s)" at the start of every session in all 7 repos, which invites the model to run it.

**H4. The validator enforces rules the contract does not state, or contradicts.** The validator has become the real contract.
- **`corrections` and `decisions` types:** the contract lists them as valid ([30_artifacts.md:13](../rules/30_artifacts.md#L13)); the validator fails them ([validate_pass.py:1122](../scripts/validate_pass.py#L1122)).
- **Task-board `spec:` link:** the contract calls it "optional" ([30_artifacts.md:19](../rules/30_artifacts.md#L19)); the validator requires it.
- **`.gitignore`:** the contract requires only `.env` ([40_workspace.md:6](../rules/40_workspace.md#L6)); the validator also requires `*.env`. `party_game` fails on that one pattern while meeting the contract.
- **Not in any rule at all:**
  - the master `_spec.md`
  - the `origin` remote
  - `docs/archive/`
  - archiving `status: superseded` docs
  - the `README.md` ban in `docs/`
- `agent-governance` fails its own validator 9 times.

**H5. Nothing can prove an upgrade lost nothing.**
- `docs/archive/` gets only a safety scan ([validate_pass.py:1258-1274](../scripts/validate_pass.py#L1258)). You can archive a plan, backlog or old handoff unread and still get 0 FAIL.
- Nothing reconciles:
  - backlog items against task-board entries
  - decision rows in old handoffs against the canonical handoff
  - phase specs against the master spec
- The only content check is the placeholder regex on the spec ([validate_pass.py:1176](../scripts/validate_pass.py#L1176)). A 3-line hand-written spec passes.
- This is exactly the "read, consolidate, don't just archive" part of your goal, and nothing checks it.

### Medium

- **M1. The document lifecycle is undefined.** See section 2. Concretely, [eng_review:85](../skills/eng_review/SKILL.md#L85) writes `_design_plan.md`, and both `avtools` and `learningtool` now use that file as their de facto spec. `learningtool_tasks.md` has `spec: docs/learningtool_design_plan.md`.
- **M2. Coverage differs by tool.**
  - Hooks deploy only to Antigravity ([deploy_LLM_contract.py:114-126](../scripts/deploy_LLM_contract.py#L114)).
  - Claude Code gets rules and skills but no SessionStart check (`:127-133`).
  - Codex gets only `AGENTS.md`, with no skills (`:134-139`), so `/create_project` and `/handoff` do not exist there.
- **M3. An upgrade collides with the one-concern and ask-before-archive rules.** An upgrade is many concerns in sequence: structure moves, YAML headers, spec writing, board merging, and a separate encoding fix (the `avtools` mojibake, which N8 says not to mix with content). [20_documents.md:22](../rules/20_documents.md#L22) also requires asking before each archive. For `avtools` that means about 12 single questions in a row. The contract has no batched approval or multi-run plan; A# tickets on the task board would fit.
- **M4. `--init` writes before it checks.** `ensure_gitignore` runs at [validate_pass.py:928](../scripts/validate_pass.py#L928), before the git probe and the secret scan. On an aborted run `.gitignore` is already modified. There is no N1 clean-tree check in existing repos.
- **M5. Smoke tests skip silently for non-Python projects.** `--run-smoke` builds a command only for Python `unittest` ([validate_pass.py:1441-1449](../scripts/validate_pass.py#L1441)). `party_game` reports "smoke: tests present in tests/" while running nothing and printing no warning.
- **M6. Supporting files and exports have no home.**
  - `docs/` allows only the `mockups/` and `archive/` subfolders ([validate_pass.py:1104](../scripts/validate_pass.py#L1104)).
  - `learningtool_phase0-benchmark_review.md` has 99 links to `evidence/*.png`, and those images were never committed (no git history).
  - Exports go to `~/.gemini/documents/` ([40_workspace.md:9](../rules/40_workspace.md#L9)), outside git, which contradicts "only pushed work crosses machines" ([60_multi-agent.md:30](../rules/60_multi-agent.md#L30)).
  - `resume builder` keeps its PDFs in `src/`, so the validator wrongly classifies it as a code repo.
- **M7. The hook and validator work out the doc prefix separately.** [session_start.py:57-61](../hooks/session_start.py#L57) ignores the `project_prefix` override that [validate_pass.py:503-520](../scripts/validate_pass.py#L503) honors. The hook also accepts uppercase `docs/NVX_handoff.md`, which the validator rejects.

### Low

- **L1. Branch and push state are unchecked.**
  - `NVX` and `avtools` are on `master`, while the contract assumes `main` ([60_multi-agent.md:32](../rules/60_multi-agent.md#L32)).
  - `NVX` is 4 commits ahead of origin; `learningtool` and `party_game` are 1 ahead each.
  - The validator only checks that a remote exists.
- **L2. `.gitignore` is matched as literal text** ([validate_pass.py:1388](../scripts/validate_pass.py#L1388)). Patterns that ignore the same files but are written differently fail.
- **L3. `errors="replace"` appears in [validate_pass.py:737](../scripts/validate_pass.py#L737)** (`.gitignore` read), which breaks the contract's own N3 rule.
- **L4. The minimal-handoff template states something false.** In `--minimal-handoff` mode it writes "initialized with … standard scaffold" ([validate_pass.py:630](../scripts/validate_pass.py#L630)) and lists files that don't exist.
- **L5. Handoff YAML headers go stale.** `r_id` in the header no longer matches `Current State`: `avtools` R73 vs R72, `resume builder` R3 vs R27, `NVX` R2 vs R8. The `updated` field is not refreshed either.
- **L6. Paths in backticks are not checked.** `learningtool` T4 cites `docs/learningtool_ui-redesign_plan.md`, which doesn't exist; only Markdown links are checked.
- **L7. The default diff mode skips new files** (`git diff --name-only HEAD`, [validate_pass.py:1513](../scripts/validate_pass.py#L1513)). New docs from an upgrade are not checked until staged.

## 2. Document lifecycle audit

| Document | Contract defines | Validator enforces | Gap found in real repos |
|---|---|---|---|
| Master spec `<prefix>_spec.md` | Only as one of 11 types; no meaning, no required sections | Must exist; placeholder check; Changelog section | 0/7 have one. `avtools` has 4 phase specs, `NVX` 4 topic specs, and 2 repos use `_design_plan.md` instead |
| Feature plan `_plan.md` | Type plus Changelog | Nothing | No rule to fold a finished plan into the spec and archive it, so plans pile up (`avtools` has 4) |
| Task board | Well defined ([30_artifacts.md:26](../rules/30_artifacts.md#L26)) | Headings; `spec:` link required | `NVX` uses `_tasks.md` for checklists (`stagemgr-probe-checklist_tasks.md`). There is no checklist or runbook type, so "merge into one board" is wrong for these |
| Handoff | Well defined schema and decision lifecycle | Required keys; superseded tag | No rule for merging decisions from older handoffs before archiving (`governance_v7-buildout_handoff.md`, `avtools_corrections.md`) |
| Retired docs | Not mentioned at all | `docs/archive/` with no checks | No `superseded_by:` link and no record of what was folded where |
| Legacy indexes | "Optional" | Allowed | Inconsistent outcomes: `learningtool` archived them, `NVX` and `avtools` kept them. New projects never have them, so upgraded and new repos differ |
| Evidence images and exports | Exports kept outside git | Only `docs/mockups/` and `archive/` allowed | 99 broken evidence links in `learningtool`; a `.docx` in `NVX/docs/` |

The one clean real example is `learningtool`'s v8.4.1 retrofit: its single backlog item reached Parked Ideas word for word. That shows a careful agent can do this; nothing checks that it did.

## 3. Verification audit (N4)

These commands are read-only, run with `PYTHONDONTWRITEBYTECODE=1` and `GIT_OPTIONAL_LOCKS=0`:
- `python -m unittest discover -s tests` → `Ran 30 tests … OK`
- `deploy_LLM_contract.py --check` → `All installed copies match the repo.`
- `cmp scripts/validate_pass.py ~/.gemini/scripts/validate_pass.py` → `identical`
- `--check-project` results:

| Repo | Result | Main causes |
|---|---|---|
| `NVX` | 31 FAIL / 5 WARN | 24 docs with no YAML header, 4 boards, root `backlog.md` |
| `learningtool` | 101 FAIL | 99 evidence links, plus no spec and `*.env` |
| `avtools` | 18 FAIL / 1 WARN | 4 phase specs, 4 superseded docs, mojibake |
| `agent-governance` | 9 FAIL / 1 WARN | No spec, 2 handoffs, broken links |
| `PC_help` | 5 FAIL | No origin remote, no spec or board |
| `resume builder` | 5 FAIL / 1 WARN | No origin remote, no spec or board |
| `party_game` | 2 FAIL | No spec, `*.env` |

**What the tooling can prove today:** layout, naming, YAML keys, required headings, `.gitignore` text, secrets and files over 25 MB, script headers, Python syntax, Markdown links, and Python-only smoke tests.

**What it cannot prove:**
- **New and upgraded projects match.** No test runs `--init` into an empty folder and checks the result.
- **Nothing was lost.** Backlog and decision counts are not reconciled.
- **The spec matches the code.** The spec has no sources or citations to check.
- **Non-Python projects still run.**
- **Work can cross machines.** Branch name and push state are not checked.
- **Behavior in Claude Code and Codex.** There are no hooks or skills there to test.

## 4. Independent architecture proposal (smallest set)

Rule of thumb: scripts check, skills judge, rules state, and hooks only nudge.

| Layer | Change | Fixes |
|---|---|---|
| **Contract (v8.4.3)** | One short "Project standard & document lifecycle" section in `30_artifacts.md`. Standard = `--check-project` 0 FAIL. Spec = what the system is now; a plan = a proposed change that folds into the spec when shipped, then the plan is archived. Board `spec:` required. Archive = `git mv` plus `status: superseded`. Allow `docs/assets/`. Retire the `corrections` and `decisions` types. Change all validator paths to `~/.gemini/scripts/validate_pass.py` | H1, H4, M1, M6 |
| **Script (standard library)** | (1) `--inventory`: a read-only manifest listing each legacy file, its proposed action and destination, and counts of backlog items and decision rows. (2) `--check-upgrade <baseline-commit>`: every baseline file is still present, moved with `git mv`, or listed in the spec's `## Sources`, and every backlog line and decision row appears word for word in the board or handoff. (3) Golden test: `--init` into a temp folder, then `--check-project`, expecting only the known FAILs. (4) Fixes for M4, M5 (warn when smoke can't run) and L1 (branch and ahead count) | H5, H2, M4, M5 |
| **Skills** | `/create_project` = call `--init`, commit, then offer `gh`; no inline templates. `/upgrade_project` (manual-only) = record a baseline hash, run `--inventory`, read every source doc in full, get one batched approval table, write the upgrade as A# tickets (one concern each), run them one per commit, and finish with `--check-project`, `--check-upgrade` and smoke all green. The spec must have `## Sources`. `/handoff`: drop the automatic retrofit call; use `--init --minimal-handoff` in repos not yet upgraded. `/eng_review`: write `_spec.md` for new projects; for mid-project work, add a "fold into spec" ticket | H2, H3, M3, M1 |
| **Hooks** | Replace the missing-files list with one line: "Not on standard — run `/upgrade_project`." Use the validator's prefix logic. Deploy SessionStart to Claude Code and skills to Codex | H3, M7, M2 |

**Don't over-engineer:**
- No automated migrator that rewrites prose. N3 forbids it, and consolidation needs judgment.
- No attempt to verify the spec against the code by meaning. Rely on `## Sources`, `file:line` citations and your approval.
- No full `--check-project` inside SessionStart. That is already ruled out for speed.
- No templates folder. Also already ruled out.
- No big-bang upgrade of all 14 repos. Upgrade each project the next time you work on it.

At most, add one `contract:` key to the handoff header, so v8.5 can see which standard a repo was upgraded to.

**Unverified:** Codex's skills folder and Claude Code's SessionStart output format are from memory, not checked on this machine. Confirm both before scoping M2.

- **Verified:** `unittest` → `Ran 30 tests … OK`; `deploy --check` → `All installed copies match the repo.`; `cmp` → `identical`; `--check-project` on 7 repos → results table above.

R2 · Open flags: 2 unverified (Codex skills folder, Claude Code SessionStart format); 9 non-git folders not sampled because they are not on this PC · Confidence: High — every High gap is tied to a file line or a command run against your real repos, and the proposal reuses what A3 already shipped instead of adding new machinery.
