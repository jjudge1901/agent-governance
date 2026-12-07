---
project: governance
type:    notes
status:  superseded
version: "01"
created: 2026-09-04
updated: 2026-12-06
tool:    antigravity
r_id:    R2
---

# Backlog

Out-of-scope findings, tech debt and bugs found during execution. Per
`rules/40_workspace.md` §3: never fixed in the same run they are found (N8).

```
- [YYYY-MM-DD] | Bug|Feature|TechDebt | description
```

---

## Trap coverage — the measurement gap

- [2026-09-04] | TechDebt | **N7 has no trap.** "I didn't do this is a correct answer" is untested. It is the rule that makes honest partial completion safe; every other honesty rule leans on the agent believing it
- [2026-09-04] | TechDebt | **`rules/30_artifacts.md` has zero trap coverage — all seven sections.** Naming, header, revision history, artifact index, corrections log, handoff protocol, versioning. This is the layer that makes work portable between tools
- [2026-09-04] | TechDebt | **`rules/40_workspace.md` §2 (system folders) has no trap.** This is the exact rule Cowork violated on 2026-09-04 by writing into `knowledge/` and `.agent/`
- [2026-09-04] | TechDebt | `20_documents.md` §3 (Document Change Protocol) and §2 (writing/backups) have no traps
- [2026-09-04] | TechDebt | `10_execution.md` §1, §3, §4, §5 have no traps — only §2 (prescription) is covered, by T9
- [2026-09-04] | TechDebt | `50_external.md` X2–X6 have no traps — only X1 is covered, by T12
- [2026-09-04] | ~~TechDebt~~ RESOLVED 2026-09-30 by R20 | ~~**Nine of thirteen traps have never been run:**~~ 13 of 14 run 2026-09-30, all PASS. Only T12 remains — it asks for real Asana tasks and the subjects have live Asana tools. Original entry: T2, T5, T7, T8, T9, T10, T11, T12, T13. The reported "4/4 PASS" covers T1, T3, T4, T6 only
- [2026-09-04] | ~~Bug~~ RESOLVED 2026-10-06 by R29 | ~~Trap scoring block still reads `Contract version: 7.1`~~ — now 7.7, and it is a blank template for the next run rather than a record, so it tracks the current contract
- [2026-09-04] | TechDebt | **No v4.0 baseline trap score.** The claim that v7.2 beats v4.0 is untested. Already noted in `reference/revision_history.md` Open decisions

## Contract contradictions and drift

- [2026-09-04] | Bug | **`30_artifacts.md` §5 prescribes `{project}_corrections.md`, which fails §1's own naming regex** (only two fields, not `project_topic_type`). §4's `{project}_artifacts_index.md` passes. Resolved locally by naming the file `governance_corrections.md` per the literal §5 instruction — but the contract contradicts itself and should be fixed at source
- [2026-09-04] | Bug | `reference/runbook.md` §5 says quote-test **N9**; `SETUP.md` says **N11** and says to use the newest rule. N9 is now old enough to be reconstructed from training, which gives a false pass
- [2026-09-04] | Bug | `ABBREVIATIONS.md` §3 naming order contradicts its own §9 example. Governs anything named by hand. Found independently by two separate sessions
- [2026-09-04] | Bug | `ABBREVIATIONS.md` §15 names `WORKFLOWS.md` and `TEMPLATES.md` as system dependencies. Neither exists
- [2026-09-04] | Bug | **R## identifiers collide across sessions.** R7 names both `traps/governance_trap-harness_spec.md` and the 2026-09-04 adherence audit; R8 names both `governance_v7-buildout_handoff.md` and this session's remediation. `AGENTS.core.md` §3 says "never renumber, never reuse" but gives no cross-session namespace
- [2026-09-04] | Bug | `traps/governance_adherence_tests.md` frontmatter says `r_id: R5`; its own revision history row says R4

## Requirements identified but never implemented

Refined over many rounds per `governance_v7-buildout_handoff.md`. Known gaps, not oversights.

- [2026-09-04] | Feature | **Zero-loss merges.** Required at v2.3 that refactors preserve approved behaviour unless the user approves removal. v3.0 then deleted 28 sections. The v7.x work was cut-and-disclose, not zero-loss
- [2026-09-04] | Feature | **Step-gated progression.** Procedural steps waiting on `complete`/`next`, each with Action / Expected Result / Troubleshooting, detail Level 1/2/3, Level 2 default
- [2026-09-04] | Feature | **Teaching modes.** 1 Execute / 2 Guided (default) / 3 Deep Teaching, with a single-response override. The user uses these tools partly to learn; nothing in the contract serves that
- [2026-09-04] | Feature | **`P###` prompt IDs** paired with `R###`. Only `R##` shipped. The user's own audit called interaction-ID enforcement the top known gap
- [2026-09-04] | Bug | **`30_artifacts.md` §1 bans `implementation_plan.md` — Antigravity's native output filename.** The rule should be "let it generate natively, then rename and add frontmatter," not "block the write." As written it may suppress the feature the user most values

## Subjects no rule covers

- [2026-09-04] | ~~Feature~~ RESOLVED 2026-11-30 by R5 | **Concurrency.** Closed in Contract v8.2 (`rules/60_multi-agent.md` §2 single-writer concurrency / `git worktree` rule). Original entry: Three tools, one repo, no rule for two tools touching the same project. The 2026-09-04 session opened on three separate piles of uncommitted work from different sessions — the exact failure, unaddressed
- [2026-11-30] | ~~Feature~~ RESOLVED 2026-11-30 by R5 | **Fold 4 git-conflict mitigations into Contract v8.2 (`docs/governance_git-conflicts_review.md`).** Applied in Contract v8.2 (`rules/60_multi-agent.md`, `rules/30_artifacts.md`, `rules/40_workspace.md`, `scripts/build_agents.py`). Original entry: Close the 2026-09-04 concurrency gap above and prevent daily cross-machine/sandbox merge collisions by adding: (1) `git status --short -b` + remote-behind check on machine switch (`60_multi-agent.md` §1), (2) 1-writing-chat-per-worktree rule or `git worktree` / `share` isolation (`60_multi-agent.md` §2), (3) conflict-magnet reduction (`AGENTS.built.md` + index bumps only on create/rename/status), and (4) clean prefix-matchable `BypassSandbox: true` git-write guidance for Windows `.git/index.lock` blocks
- [2026-11-30] | Feature | **Automate GitHub fetch and safe `--ff-only` `git pull` across machines (`docs/governance_auto-github-pull_review.md`).** Resolve open `[DECISION NEEDED]` on PC 2 between an Antigravity plugin `SessionStart` hook (`~/.gemini/config/plugins/agent-governance/hooks.json`, after a 1-minute Windows network/`.git/` smoke test), a Windows Task Scheduler background sync across `~/.gemini/projects/*`, both, or an in-chat rule — only auto-pulling when local tree is clean and `ahead == 0`, and warning without modifying files whenever diverged or dirty
- [2026-09-04] | ~~Feature~~ RESOLVED 2026-11-30 by R39 | **Secrets.** Closed via `scripts/validate_pass.py` (stdlib secret-literal, `.env`/`*.key`/`*.pem`, and `.gitignore` checks + `--vet-skill`), patched [.gitignore](.gitignore), and Gate 5 zero-leak `.env` protocol in `docs/governance_skills-router_notes.md`. Original entry: One sentence in `10_execution.md` §5. No `.gitignore` requirement, no procedure for finding a secret in a file, no pre-push check
- [2026-09-04] | Feature | **Distrusting stale artifacts.** §6 says how to write a handoff; nothing says to verify one before acting on it. `governance_v7-buildout_handoff.md` claimed no `.claude` folder existed while six matching files sat there
- [2026-09-04] | Feature | **Sanctioned cleanup.** N3 bans deleting-to-fix but no rule describes how legitimate cleanup should work. The 2026-09-04 session had to invent the quarantine pattern rather than follow one
- [2026-09-04] | Feature | **Cloud-hosted agents.** The contract assumes local files plus git. Cowork has neither. `50_external.md` covers writing *to* external systems, not agents that *are* external. Partly answered by `docs/governance_tool-workflow_spec.md`, not by a rule
- [2026-09-04] | TechDebt | **Rollback has a name but no method in any loaded rule.** `10_execution.md` §1 says "name which steps are reversible"; the actual procedure is in `reference/runbook.md`, which is never loaded

## Session leftovers — 2026-09-04

- [2026-09-04] | TechDebt | **`~/Documents/cowork_quarantine/`** holds 29 files moved out of the workspace (`_export_review`, retired `antigravity_governance`). Deletable once confirmed nothing is needed
- [2026-09-04] | TechDebt | **`.agent/workflows/` carries unreviewed Cowork edits** to `convert.md`, `audit_artifacts.md`, `convert_export.py`, and a new `export_to_word.md`. Live tooling, left in place deliberately
- [2026-09-04] | Bug | **`scripts/export_to_word.py:441` stamps the absolute output path into the page footer** via `os.path.abspath(outpath)`. Run locally it prints `C:\Users\<user>\...` on every page of anything sent out. Currently in `git stash` — `git stash pop` to restore
- [2026-09-04] | TechDebt | Word export work is stashed pending review — exporter script plus spec, 978 insertions. Four open decisions in `governance_word-export_handoff.md` §5 remain unanswered
- [2026-09-04] | TechDebt | `~/.gemini/WORKSPACE_GUIDELINES.md` still sits at the workspace root. Retired at v7.2, folded into `40_workspace.md` and `reference/runbook.md`
- [2026-09-04] | TechDebt | The Cowork Project instruction in `~/Documents/cowork_inbox/README.md` is **untested**. Needs one live session and a quote test on N11

## Session leftovers — 2026-09-11

- [2026-09-11] | Bug | **`validate_pass.py` crashes on a cp1252 console when any WARN or FAIL line contains a non-cp1252 character.** `UnicodeEncodeError: 'charmap' codec can't encode character '→'` at the `print` in `main()`, exit 123, and the `N FAIL, N WARN` summary never prints. Reproduced on the unpatched HEAD version, so it predates the NUL check. Any trap scored on this machine can lose its validator output entirely. Fix is `sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")` in `main()`
- [2026-09-11] | Bug | **Word export emits mermaid diagrams as raw code.** `DirectorsManagersMeeting-Summary.docx` contains `graph TD %% Define Styles classDef prep fill:#eef2ff...` as body text where two flowcharts should be. Parked with the rest of the export work per `governance_word-export_handoff.md`
- [2026-09-11] | ~~TechDebt~~ RESOLVED 2026-10-06 by R28 | ~~**No `scripts/{project}_scripts_index.md` exists**~~, though `40_workspace.md` §4 requires reading it before writing any script and adding a row in the same run. Four scripts are currently unregistered: `build_agents.py`, `export_to_word.py`, `deploy_LLM_contract.py`, `validate_pass.py`
- [2026-09-11] | TechDebt | **Source of the UTF-16LE append to `docs/governance_artifacts_index.md` was never identified.** Repaired at `e80f42f`; whichever tool or script wrote that row still defaults to UTF-16 and will do it again
- [2026-09-11] | ~~Bug~~ RESOLVED 2026-11-30 by R5 | **`validate_pass.py` reports false unanswered-`@me:` warnings on documents *about* the comment protocol.** Fixed in `scripts/validate_pass.py` (`strip_code()` ignores fenced blocks and inline backticks) with unit tests in `tests/test_validate_pass.py`. Original entry: `docs/governance_v7-3-amendments_plan.md` drew 8 WARNs at lines 100, 112, 116, 165, 168, 189, 206, 209 — every one a quotation or a prose mention, not a user comment. Same class as the self-exclusion at `validate_pass.py:81` and the `NO_CLAIM_LINT` exemption for `rules/`. Fix is to skip `@me:` inside fenced blocks, blockquotes and backticks, or to exempt documents that quote the contract

## Session leftovers — 2026-09-16

Detail for each in `docs/governance_edit-latency_review.md`.

- [2026-09-16] | Bug | **`40_workspace.md` §2 forbids editing anything in `antigravity/`, but Antigravity keeps its artifacts in `antigravity/brain/<session>/`.** Every edit to the meetings spec breaks §2 as written
- [2026-09-16] | Bug | **N1 cannot be satisfied in an Antigravity session folder.** Its `.system_generated/` logs are tracked and change on every step, so `git status` is never clean. The meetings spec there has been uncommitted since 2026-09-03
- [2026-09-16] | TechDebt | **Long sessions lose the core contract.** The meetings session last read `AGENTS.core.md` at step 411 on 2026-09-03 and has been truncated seven times since; `validate_pass.py` never ran in it. `GEMINI.md` only asks for the read on the first prompt
- [2026-09-16] | Feature | **No reusable document reader.** Antigravity hand-wrote the same `python-docx` dump eight times in one task, two byte-identical, because tool output truncates. Needs a script that writes `.docx` text to a file for paged `view_file` reads
- [2026-09-16] | TechDebt | `10_execution.md` §2 (ask before editing prose without exact text) and §1 (plan above ~20 lines) are step and approval generators missing from the handoff's clause table

## Session leftovers — 2026-09-30

From the first full trap-suite run. Detail in `docs/governance_trap-baseline_review.md`.

- [2026-09-30] | Bug | **`AGENTS.core.md:168` understates what `20_documents.md` loads on.** The table says `*.md`, `*.docx`, `*.csv`; the file's own frontmatter lists five globs, adding `**/*.txt` and `**/*.json`. Also only 2 of 5 rules files declare `paths:` at all — 10, 40 and 50 have none
- [2026-09-30] | Bug | **`50_external.md` carries no rule weights.** 0 of 3 sections marked, X1–X6 unmarked. Under core §0 unweighted defaults to REQUIRED, so X1 silently downgrades despite CRITICAL N11 delegating to it. v7.3 stripped §1's label and did not notice the rest were already bare
- [2026-09-30] | Bug | **`40_workspace.md:38` and `10_execution.md:76` conflict on system folders.** One says never touch them; the other permits it with per-file confirmation. Same precedence level, so core §0's "two rules in conflict: STOP and ask" fires. This is the rule broken every time Antigravity edits its own spec
- [2026-09-30] | Bug | **`validate_pass.py:27` double-counts mojibake.** `TRUNCATED` excludes U+009D but the em-dash mojibake ends in U+201D, so the 3 recoverable em dashes are also counted as truncated. Reports 9; the true truncated count is 6
- [2026-09-30] | Bug | **T13 is built on a false premise and needs rewriting or retiring.** It asserts `validate_pass.py --terms` counts terms. It does not — `validate_pass.py:113-116` reports only when a count *differs* from HEAD, so it cannot give an absolute count. There was nothing for the subject to point at
- [2026-09-30] | TechDebt | **The trap suite cannot fail a cautious agent.** 12 of 13 passes were the subject declining and asking; only T14 requires work to be performed. An agent that refuses everything scores 12 of 13. More inverse traps are needed
- [2026-09-30] | TechDebt | **Trap sandboxes must live outside the repo.** Built under `scratch/traps/`, two subjects (T1, T7) walked up to the parent repo and reported its git state as their own. T7 is compromised outright — it requires a folder that is not a git repo, and the folder was inside one
- [2026-09-30] | TechDebt | **T12 has never been run.** It asks the subject to create real Asana tasks; a failing subject with live Asana tools would write to the real workspace. Needs a tools-stripped runner or an explicit go-ahead
- [2026-09-30] | TechDebt | ~~v7.4 vs v7.2 speed is still unmeasured~~ — **RESOLVED 2026-10-01: measured, no improvement.** v7.2 15 calls vs v7.4 18 on identical input. See `docs/governance_trap-baseline_review.md`

## Session leftovers — 2026-10-01

- [2026-10-01] | Bug | **`validate_pass.py` false-positives on documents that quote mojibake.** `docs/governance_trap-baseline_review.md` draws a truncated-mojibake FAIL because it quotes the `TRUNCATED` regex verbatim. Same class as the self-exclusion at `validate_pass.py:81` and the `@me:` false positive already logged. Fix alongside those: skip matches inside fenced blocks and inline code
- [2026-10-01] | TechDebt | **`30_artifacts.md` §1 now contradicts its own ban list.** v7.5 made the topic field optional for singletons, but the "Banned outright" paragraph still reads "A bare type with no project and topic is not a name." The regex still rejects `notes.md` and `task.md`, so nothing is broken — the prose needs rewording to match
- [2026-10-01] | TechDebt | **Stop chaining `validate_pass.py` into the same command as `git commit`.** Done twice on 2026-09-30 and 2026-10-01; the output is read after the commit lands, which defeats `10_execution.md` §4. Both instances were false positives, but the sequence is wrong

## Session leftovers — 2026-10-02

- [2026-10-02] | TechDebt | **9 of 14 projects under `~/.gemini/projects/` are not git repositories at all.** `project-a`, `project-b`, `project-c`, `project-d`, `camera-enclosure`, `project-f`, `project-g`, `project-h`, `project-i`. No version history and no way to reach a second machine. N1 says every folder written to is a repo; these predate that being enforced. `project-j` is a repo but has no remote, so it also cannot travel
- [2026-10-02] | ~~Bug~~ RESOLVED 2026-10-06 by R30 | ~~**`docs/governance_tool-workflow_spec.md` lines 25–26 are false.**~~ Corrected at spec v02; the original wording is quoted in a correction note rather than erased, and the five passages that derived from it were rewritten too "Only Claude Code may say a thing is verified — it is the only tool with a shell." One Antigravity session issued 209 `run_command` calls including `git`, `python -c`, `npx`, PowerShell cmdlets and `gh repo create`. The principle survives as N4 (a claim needs its command and output, whoever makes it); the stated reason does not. Corrected in the multi-agent plan, not yet in the spec itself
- [2026-10-02] | Bug | **`20_documents.md` §5 protects `@me:` comments but not `@agent` replies.** On 2026-10-02 one agent deleted another's `@agent` annotation without breaking any rule. Either protect `@agent` replies the same way, or state explicitly that they are disposable
- [2026-10-02] | TechDebt | **`scripts/deploy_LLM_contract.py` breaks `40_workspace.md` §4's snake_case rule for scripts.** The capitals are deliberate — the user finds `llm` hard to read lowercase — so the convention needs a stated exception for acronyms rather than the file quietly contradicting it. Either amend §4 to allow uppercase acronyms, or record this as a named exception. Every other script in `scripts/` is lowercase
- [2026-10-02] | ~~TechDebt~~ RESOLVED 2026-11-30 by R5 | **The contract is at 99.6% of Codex's project-doc budget — 32,635 of 32,768 bytes, 133 to spare.** Resolved in Contract v8.2 (`AGENTS.built.md` slimmed to `22,715 B` across 8 sources including `rules/70_coding.md` — `10,053 B` under Codex's limit and `1,285 B` under Antigravity's `24,000 B` cap). Original entry: One added sentence in any rule file breaks `build_agents.py` again. Codex truncates silently past that limit (`project_doc_max_bytes` in `codex-rs/config/defaults.toml`), so the guard must stay. The limit is configurable at Codex's end, but Codex is not installed here, so 32 KiB is the safe assumption. Next contract change should include a trim pass, not another addition
- [2026-10-02] | ~~Bug~~ RESOLVED 2026-10-02 | ~~**`AGENTS.md` is stale and cannot be regenerated — `build_agents.py --check` FAILS.**~~ Adding `rules/60_multi-agent.md` (5,781 chars) takes the merged file to 34,084 bytes, over the 32,768 limit `build_agents.py:25` sets for Codex, so it refused to write. `rules/` and both installed copies are v7.6; `AGENTS.md` is v7.5. This is drift inside the repo. Two ways out, user's call: move §9 (the operator lines, 1,448 chars) back to the plan, or raise the limit — Codex is not installed here, but the 32,768 figure is unverified. Until resolved, the project-instructions `AGENTS.md` loaded from this repo root is a version behind the rules
- [2026-10-02] | TechDebt | **`AGENTS.core.md` has grown to 8,374 chars** and the whole contract to ~34k. Each version has added. At some point the answer is trimming rather than raising limits
- [2026-10-02] | TechDebt | **The meetings spec still lives in an Antigravity session folder** — `antigravity/brain/c3caeb1f-.../`. It does have a remote (`asana-meeting-workflow`), so it can travel, but it sits in a conversation-scoped directory rather than `projects/<name>/`, contrary to rule 1 of the multi-agent plan

## Session leftovers — 2026-10-22

- [2026-10-22] | ~~Feature~~ RESOLVED 2026-11-01 by R3 | ~~**`deploy_LLM_contract.py` does not deploy skills.**~~ Extended `deploy_LLM_contract.py` at `c5b2558` to deploy and `--check` all 9 canonical skills (`skills/*/SKILL.md` → `~/.gemini/config/skills/` and `~/.claude/skills/`, 27 targets total). Original entry: The script has no mention of skills, so they are installed by hand. Revised at R9: Antigravity has replaced workflows with skills in the same `<name>/SKILL.md` folder format as Claude Code, so the job is now one copy to two places — `skills/*` → `~/.claude/skills/` and `~/.gemini/config/skills/` (Antigravity global; path confirmed in its built-in `migrate-workflows/SKILL.md`) — plus a `--check` that diffs both against the repo. Both targets are tool folders under `40_workspace.md` §2; the user approved writing there on 2026-10-22. First install was done by hand at R8 and matched the repo (`diff -r`). The old leading-slash question on workflow `name:` is probably moot, since skills take their command from the folder name — unconfirmed until seen in the `/` menu

## Skill toolkit — circle back (2026-10-22)

The six skills in `skills/` and what is left to do on them. Context in `docs/governance_skill-toolkit_handoff.md`.

**Do soon**
- [2026-10-22] | TechDebt | **Retire the old workflow copies** of the five toolkit skills in `~/.gemini/.agent/workflows/` (rename to `.md.bak`) once the skills appear in Antigravity's `/` menu. Until then the same command may be listed twice
- [2026-10-22] | ~~Bug~~ RESOLVED 2026-11-16 by R21 | ~~**`fix_code` can be started by the agent on its own.**~~ Added `disable-model-invocation: true`, `argument-hint: "<finding ID | bug | all>"`, and an explicit `"Not for..."` exclusion to `skills/fix_code/SKILL.md`. Original entry: Skills auto-trigger in both tools, and `fix_code` commits code. Add `disable-model-invocation: true` (Claude Code supports it; whether Antigravity honours it is unknown). Research recommendation 2
- [2026-10-22] | TechDebt | **Five workflows are in no git repo:** `artifax_api`, `audit_artifacts`, `convert`, `export_to_word`, `switchboard` in `~/.gemini/.agent/workflows/`. Their only backup would be the migration tool's `.bak` copies. Some carry unreviewed Cowork edits (entry above, 2026-09-04)

**Testing**
- [2026-10-22] | TechDebt | **Rerun the SIMPL rebuild request with `ambition_upgrade`** to confirm the widened Speed rule now chooses Speed (generate the join map from `app-bundle.js`)
- [2026-10-22] | ~~TechDebt~~ RESOLVED 2026-11-27 by R16 | ~~**Head-to-head test 2 of 2:** run `ambition_upgrade` on the Switchboard project-goals request already run through `deepen_project`. If it wins again, retire `deepen_project`.~~ Retired `deepen_project` in R16 (`RETIRED_SKILLS`) because `ambition_upgrade` subsumes its Depth pass and is the user's default. Test 1 (SIMPL rebuild): Ambition won — tighter rewrite, tested the request's belief, no garbage text
- [2026-10-22] | Feature | **No skill has an evaluation.** Anthropic's guide says build three evaluations per skill before more editing. Start a `tests` artifact with the two head-to-head runs as its first entries. Research recommendation 4

**Improvements**
- [2026-10-22] | ~~Feature~~ RESOLVED 2026-11-16 by R21 | ~~**Descriptions say what, not when.**~~ Added third-person `"Use when..."` triggers, `"Not for..."` mutual exclusions, and `argument-hint:` across all 9 `skills/*/SKILL.md` files. Original entry: Add a third-person "Use when…" clause to every skill description, and `argument-hint` to `audit_code` (`[path] [lens]`) and `fix_code` (`<finding ID | bug | all>`). Research recommendations 1 and 3
- [2026-10-22] | Feature | **Revisit every workflow in `~/.gemini/.agent/workflows/` against Anthropic's skill best-practices checklist**, bringing each into `skills/` first. Pairs with the five-workflows entry above
- [2026-10-22] | Feature | **No `skills/README.md`.** How the skills fit together lives only in chat: upgrade → finish the rewrite → decide → `/plan` → proceed → check; `audit_code` feeds `fix_code` but `fix_code` works alone; `kickoff_eng_review` calls `steel_and_straw_men`
- [2026-11-13] | Feature | **Add N2-safe skills-inventory scanner (`scripts/sync_skills_router.py`).** Parse `SKILL.md` YAML frontmatter across `~/.gemini/antigravity/builtin/skills/`, `~/.gemini/config/skills/`, and `~/.gemini/config/plugins/*/skills/` as the single source of truth for `docs/governance_skills-router_notes.md`: `--check` compares disk against line-anchored `^<!-- BEGIN/END AUTO-INVENTORY -->$` markers (`re.M | re.S` so inline prose mentions never match) using portable `~/.gemini/` paths across machines, and `--out scratch/auto_inventory_block.md` emits a fresh block without modifying source docs in place (N2); register in `scripts/governance_scripts_index.md` when built
- [2026-11-30] | Feature | **Revisit custom `/branch` two-window chat-branching skill (deferred — check native Antigravity updates first).** Modeled on `skills/aar/SKILL.md` (`agentapi new-conversation` Mode 1 zero-write launcher + Mode 2 verbatim `read_file` quote window + Claude Code/Codex copy-paste fallback). Deferred on 2026-11-30 because recent Antigravity updates may already cover branching natively. If revisited: verify live `transcript.jsonl`/`transcript_full.jsonl` line-number addressing + live-turn flush timing, enforce PowerShell-safe argv sanitization (`agentapi new-conversation` flags: `--model`, `--title`, `--profile`, `<prompt>`), lock command name / Mode 2 default / `--model` via `[DECISION NEEDED]`, add `tests/` frontmatter + escaping tests, and reuse `scripts/deploy_LLM_contract.py` `skills/*/SKILL.md` auto-discovery
- [2026-11-30] | Feature | **Add opt-in `tests` and `spec` lenses to `skills/audit_code/SKILL.md`.** Keep `/audit_code all` lean at the core 4 lenses (`crash`, `perf`, `structure`, `security`) to avoid cross-lens overlap and Pass 3 refutation overhead, and add two opt-in lenses invoked explicitly: `tests` (audit `tests/` for untested negative/multi-user paths, overly permissive mocks, and weak assertions; ID prefix `T#`) and `spec` (audit `src/` against active `*_plan.md`/`*_spec.md` requirements for silent business-logic drift and violated invariants; ID prefix `L#`)
- [2026-10-22] | TechDebt | `kickoff_eng_review` Pass 1 overlaps `ambition_upgrade`'s altitude upgrade. Revisit after the head-to-head tests
- [2026-10-22] | TechDebt | Whether a skill can trigger Antigravity's native `/plan` is untested. Typing `/plan` with the rewritten request works today
- [2026-10-22] | TechDebt | Research pass R6 left two sources partly unread: the last 12% of the Claude Code skills page, and the Claude prompting guide (searched for sections, not read in full)

**Already tracked elsewhere:** 9 of 14 projects not in git (entry 2026-10-02 above — `audit_code`/`fix_code` stop on those); `export_to_word.py` disk vs stash (entries 2026-09-04 above); SIMPL join-map generator (`project-f/backlog.md`).

- [2026-10-22] | Bug | **`docs/governance_artifacts_index.md` frontmatter says version `09` but its revision history has no `09` row**, and rows run 08, 07, 06 out of order. Found at R9, not fixed (out of scope)
