---
project: governance
topic:   v8-2-slim-down
type:    plan
status:  superseded
version: "03"
created: 2026-11-24
updated: 2026-11-30
tool:    antigravity
r_id:    R5
---

# Contract v8.2 Chat-Startup Slim-Down — Applied Plan

**STATUS: APPLIED IN CONTRACT v8.2 (`2026-11-30`, `R5`).** Approved by user and applied together with `docs/governance_git-conflicts_review.md` (`A1`–`A4`), `rules/70_coding.md` (Ponytail 7-step ladder + plain-English naming + loud-error defaults), and 1-line `70_coding.md` pointers in `/eng_review`, `/audit_code`, and `/fix_code`.

---

## 1. Objective

Make starting a new chat fast again across Antigravity updates and newer reasoning models (such as Gemini 4 Carbon High) **with zero guardrail removal (`N1`–`N11` and all rule examples preserved) and zero history loss**. Specifically:

1. **Fix the broken v8.1 Antigravity plugin rule loader and prevent double-loading** by deploying one consolidated file (`~/.gemini/config/plugins/agent-governance/rules/AGENTS.md`, `< 24,000` B), renaming repo-root `AGENTS.md` to `AGENTS.built.md` so Antigravity never loads two copies in `agent-governance`, and shrinking `~/.gemini/GEMINI.md` to a 1-line pointer (`<= 150` B).
2. **Eliminate 3×–4× internal rule duplication without cutting guardrail examples** and downgrade `AGENTS.core.md` `§3a` prose/sentence-length style from `CRITICAL` to `REQUIRED` so High-thinking models stop policing word counts on every reply.
3. **Streamline Project Mode startup while enforcing the Zero-Loss Handoff Rule** — run only bare `git status --short` + `read_file` on `docs/{project}_handoff.md` at startup (deferring `_artifacts_index.md` and `@me` checks to artifact work), keep `Locked Decisions` and `Corrections` uncapped with zero auto-archiving, link `file:line` instead of pasting command/code blocks, and log only permanent constraints.
4. **Trim bloated governance skill YAML descriptions (`<= 180` chars) and maintain a 1-click UI toggle list** for bundled external Antigravity plugins and unused MCP servers.

---

## 2. Measured Baseline (`R1`–`R5.2`, 2026-11-24)

All numbers below come directly from the live `R1`–`R5.2` evaluation in `agent-governance` on Gemini 4 Carbon (High):

| Bottleneck | Measured Baseline (`v8.1`) | Startup Cost Observed |
|:---|:---|:---|
| **1. Bundled external plugins, MCPs, & long skill descriptions** | `72` skills in `<skills>`: `49` from 5 Science plugins (`genomics` `15`, `chemistry` `14`, `structural-biology` `13`, `scientific-literature` `6`, `science-overview` `1`) + `6` from `chrome-devtools-plugin` = **`55` external plugin skills**, plus `9` governance (`aar` desc = `571` chars, `create_project` = `522` chars) + `8` built-in; `6` MCP servers (`3` returning zero tools) | Injects `55` unrelated domain skills, `1` science rule, long YAML descriptions, and `6` server handshakes before Turn 1 begins |
| **2. Broken v8.1 plugin rule filenames, `24 KB` cutoff, & path deduplication** | `deploy_LLM_contract.py` writes 7 header-stripped files (`AGENTS.core.md`, `10..60.md`) into `~/.gemini/config/plugins/agent-governance/rules/`; Antigravity plugins auto-load `rules/AGENTS.md`, so `0` of 7 load. Repo-root `AGENTS.md` (`32,579` B) hits Antigravity's `24,000` B cap (`8,593` B cut off), and Antigravity deduplicates rules by **file path** (`agy-customizations/SKILL.md:93`), not content | Forces outside-workspace fallback `read_file` calls in other projects, `N10` recovery reads in `agent-governance`, and `2×` double-loading if repo-root `AGENTS.md` stays alongside `plugins/.../rules/AGENTS.md` |
| **3. Multi-file rule duplication & `CRITICAL` word-count policing** | `~/.gemini/GEMINI.md` (`~4,000` B) + `AGENTS.md` (`32,579` B) = `~36.5 KB` active every turn (repeating Turn-1 Gate, match-count rules `4×`, external-write rules `4×`, `validate_pass.py` `3×`, folder tree `3×`), plus `§3a` marking `20–25 words/sentence` `CRITICAL` | `R1` took `24s` with `0` tool calls just to ask the 4-option intake question |
| **4. Startup cascade & chore-heavy handoff bullets** | Entering Project Mode (`R2`) chains a 5-folder check + `git status`, greps all `.md` files for `@me` comments (`20_documents.md` §5), and reads `docs/governance_handoff.md` (`23,478` B across `43` bullets, avg `519` chars, max `1,016` chars) + `docs/governance_artifacts_index.md` (`11,579` B) = `35,057` B | `R2` took `2m 38s` before writing the first word of the reply, and chaining PowerShell onto `git status` breaks `"Always allow git status"` prefix matching |

---

## 3. Files Touched (Only After User Approval)

### 3.1 Contract & Rule Files
1. `AGENTS.core.md` (`Revise` — bump version `8.1` → `8.2`, keep `N1`–`N11` and `§2` `CRITICAL` and intact, downgrade `§3a` prose/sentence-length style from `CRITICAL` to `REQUIRED` while keeping `§3b` `R##` table `CRITICAL`, and remove cross-file duplicate phrasing).
2. `rules/10_execution.md` (`Revise` — bump to `v8.2`, deduplicate repeated match-count / external-write lines already in `AGENTS.core.md` and `20_documents.md` without altering the 12-call wander budget, 3-strike cap, prescription check, or `validate_pass.py` requirement).
3. `rules/20_documents.md` (`Revise` — bump to `v8.2`, scope `§5` `@me` comment checks to target files read before editing plus `validate_pass.py` rather than a repo-wide shell scan at the start of every run; keep `§2` `scratch/*.backup` and `§1`–`§4` intact).
4. `rules/30_artifacts.md` (`Revise` — bump to `v8.2`, make `§4` `_artifacts_index.md` read on-demand when creating/renaming/editing artifacts rather than at cold chat startup while keeping per-edit index updates intact, and codify the **Zero-Loss Handoff Rule** in `§5`).
5. `rules/40_workspace.md` (`Revise` — bump to `v8.2`, replace the duplicate 9-line ASCII folder tree with a concise 5-folder rule pointing to `/create_project`, and update `§5` `AGENTS.built.md` reference).
6. `rules/50_external.md` (`Revise` — bump to `v8.2`, remove introductory prose duplicated from `N11` while keeping `X1`–`X6` `CRITICAL` and intact).
7. `rules/60_multi-agent.md` (`Revise` — bump to `v8.2`, simplify `§1` Project Mode startup to bare `git status --short` + `read_file` on `docs/{project}_handoff.md`, defer `_artifacts_index.md` until artifact work, remove duplicate ASCII scaffold tree in `§9`, and allow `"agent v8"` / `"our contract"` / `"our rules"` aliases when `agent-governance` is already open).
8. `AGENTS.built.md` (`Rename/Regenerate` from `AGENTS.md` via `scripts/build_agents.py` — target `<= 22,000` bytes, safely under Antigravity's `24,000`-byte per-file cap and Codex's `32,768`-byte cap, and not auto-discovered as a second workspace-root `AGENTS.md` inside `agent-governance`).

### 3.2 Build, Deploy, & Validator Scripts
9. `scripts/build_agents.py` (`Revise` — write merged output to `AGENTS.built.md` instead of repo-root `AGENTS.md`, enforce `ANTIGRAVITY_MERGED_BYTE_LIMIT = 24_000` alongside `CODEX_BYTE_LIMIT = 32_768`, and remove the obsolete `12,000`-char per-source check).
10. `scripts/deploy_LLM_contract.py` (`Revise` — preserve `1360cf0`'s `RETIRED_SKILLS = ("kickoff_eng_review",)` cleanup, deploy `AGENTS.built.md` to `~/.gemini/config/plugins/agent-governance/rules/AGENTS.md` and `~/.codex/AGENTS.md`, prune the 7 retired split files inside `plugins/agent-governance/rules/`, and replace the `~4,000` B duplicate block in `~/.gemini/GEMINI.md` with a 1-line pointer `<= 150` B).
11. `scripts/validate_pass.py` + `tests/test_validate_pass.py` (`Revise` — strip fenced code blocks and inline `` `...` `` code spans before counting `MARKERS` and `@me` comments per `backlog.md:67,95`, add `AGENTS.built.md` to `NO_CLAIM_LINT`, and exempt `NO_CLAIM_LINT` rule files from `PUNCT` count-decrease failures during rule deduplication).
12. `scripts/governance_scripts_index.md` (`Revise` — update `v05` → `v06` rows for `build_agents.py`, `deploy_LLM_contract.py`, and `validate_pass.py`).

### 3.3 Skills & Reference Changelog (Zero New Files Created)
13. `skills/handoff/SKILL.md` (`Revise` — add the **Zero-Loss Handoff Rule** in Pass 3 and update the Pass 5 resume prompt to drop upfront `_artifacts_index.md` reads when no artifact is touched).
14. `skills/create_project/SKILL.md`, `skills/eng_review/SKILL.md`, & `skills/aar/SKILL.md` (`Revise` — trim YAML `description:` in `aar` (`571` → `<= 180` chars) and `create_project` (`522` → `<= 180` chars), drop upfront `_artifacts_index.md` startup reads in prompts, and point `/aar` Pass 2 rule fallback to `~/.gemini/config/plugins/agent-governance/rules/AGENTS.md`).
15. `reference/revision_history.md` (`Revise` — add the Contract v8.2 changelog entry required by `AGENTS.core.md` §4).

---

## 4. Exact Proposed Changes (Plain-Language Summary)

### Change A — Fix Antigravity Plugin Rule Loading & Prevent `2×` Double-Loading
- **Current defect:** `deploy_LLM_contract.py` writes 7 separate files (`AGENTS.core.md`, `10..60.md`) into `~/.gemini/config/plugins/agent-governance/rules/`, where Antigravity ignores them because plugins auto-load `rules/AGENTS.md`. Meanwhile, Antigravity deduplicates rules by **resolved file path** (`agy-customizations/SKILL.md:93`), not content—so keeping repo-root `projects/agent-governance/AGENTS.md` alongside `plugins/agent-governance/rules/AGENTS.md` would load the contract **twice** whenever `agent-governance` is open.
- **Proposed change:**
  1. Have `scripts/build_agents.py` write the merged contract to **`AGENTS.built.md`** (removing repo-root `AGENTS.md`) and enforce **`<= 24,000` bytes** so Antigravity never truncates a single line.
  2. Have `scripts/deploy_LLM_contract.py` copy `AGENTS.built.md` to **`~/.gemini/config/plugins/agent-governance/rules/AGENTS.md`** and **`~/.codex/AGENTS.md`**, delete the 7 unused split files inside `plugins/agent-governance/rules/` (while keeping `RETIRED_SKILLS` cleanup from `1360cf0` and keeping split `~/.claude/rules/*.md` for Claude Code), and verify `[agent-governance](customization://agent-governance)` is enabled in UI.
  3. Shrink `~/.gemini/GEMINI.md`'s managed block from `~4,000` B to a **1-line pointer (`<= 150` B)** so two Turn-1 Gates are never loaded at once.

### Change B — Remove 3×–4× Duplicate Blocks Only (`0%` Guardrail Loss) & Fix `§3a` Weight
- **Current defect:** Across `GEMINI.md`, `AGENTS.core.md`, and `rules/10..60.md`, the same rules are repeated 3–4 times, and `AGENTS.core.md` `§3a` marks `80% ASD-STE100` / `~20–25 words per sentence` as `CRITICAL` (contradicting `§0` and making High-thinking models police sentence length on every turn).
- **Proposed change:**
  - **Keep 100% of `N1`–`N11` rules, `X1`–`X6` rules, and concrete examples intact** (`"Asana" inside "Asanas"`, session-folder bypass bans, 3-condition `N2` batching, visual mockup regex).
  - Remove **only** cross-file duplicates (duplicate match-count lines in `10_execution.md`, duplicate ASCII folder trees in `40_workspace.md` and `60_multi-agent.md` §9, duplicate intro in `50_external.md`, and duplicate handoff schema block in `60_multi-agent.md`), bringing `AGENTS.built.md` comfortably below Antigravity's `24,000`-byte cap (`~20–22 KB`, down from `36.5 KB` combined `GEMINI.md` + `AGENTS.md`).
  - Change `AGENTS.core.md` `§3a` (Communication Standard) from `CRITICAL` to **`REQUIRED`**, keeping `§3b` (`R##` Completion Evidence Table) `CRITICAL`.

### Change C — Bare Startup Checks + Zero-Loss Handoff Rule (Locked in `R7`)
- **Current defect:** Entering Project Mode chains a PowerShell 5-folder check onto `git status` (breaking `"Always allow git status"` prefix matching), runs a repo-wide `@me` grep, and reads `_artifacts_index.md` (`11,579` B) on every chat start.
- **Proposed change:**
  1. **Bare Startup Checks (`60_multi-agent.md` §1):** On entering Project Mode, run **only** bare `git status --short` + `read_file` on `docs/{project}_handoff.md` in parallel (running `/create_project` Retrofit only if `.git/` or `_handoff.md` is missing).
  2. **Zero-Loss Handoff Rule (`30_artifacts.md` §5 & `skills/handoff/SKILL.md` — replaces `_history_log.md` rollover and `<= 200`-char caps):**
     - **No character cap, no line cap, and no auto-archiving** on `## Locked Decisions` or `## Corrections` — keep full `"what + why | ruled out + why"` and exact user quotes/examples.
     - **Link to `file:line`** instead of pasting long shell commands or code blocks inside handoff bullets.
     - **Log only permanent decisions/constraints** (skip temporary draft-staging chores already in `git log`), and **only archive superseded milestones with explicit `[DECISION NEEDED]` approval** if a handoff nears `read_file`'s `46 KB` / `800`-line single-read limit.
  3. **On-Demand Artifact Index (`30_artifacts.md` §4):** Read `docs/{project}_artifacts_index.md` only when creating, renaming, promoting, superseding, or editing an artifact (or running `/handoff`).
  4. **Targeted `@me` Comment Check (`20_documents.md` §5):** Check for unanswered `@me` HTML comments inside target documents when reading before an edit + via `validate_pass.py` (repo-wide grep only when asked to sweep/review docs).
  5. **Open-Workspace `agent-governance` Alias Recognition (`60_multi-agent.md` §1):** Allow direct Project Mode entry when `agent-governance` is open and the prompt names `"agent-governance"`, `"agent v8"`, `"our contract"`, or `"our rules"`.

### Change D — Skill Description Trim & External Plugin / MCP UI Toggle Checklist
- **Repo skill frontmatter trim:** Shorten YAML `description:` in `skills/aar/SKILL.md` (`571` → `<= 180` chars) and `skills/create_project/SKILL.md` (`522` → `<= 180` chars) so `<skills>` injects concise triggers every turn.
- **User UI toggles (live, no restart, no `config.json` script edits per `40_workspace.md` §2):**
  - Science plugins (`49` skills + `1` rule + `1` MCP server): [chemistry](customization://chemistry), [genomics](customization://genomics), [structural-biology](customization://structural-biology), [scientific-literature](customization://scientific-literature), [science-overview](customization://science-overview)
  - Browser debugging plugin (`6` skills, when not debugging web apps): [chrome-devtools-plugin](customization://chrome-devtools-plugin)
  - Unused / zero-tool MCP servers (**Additional Options (...) > MCP Servers**): `cloudrun`, `firebase-mcp-server`, `genkit-mcp-server` (when unused)

---

## 5. What Will NOT Change

1. **All 11 Non-Negotiables (`N1`–`N11`), `X1`–`X6`, and all concrete rule examples stay intact** — zero guardrail clauses or examples are deleted.
2. **Question Protocol (`§2`, `CRITICAL`), Plain-Language Reporting (`§3a`, `REQUIRED`), and `R##` Evidence Tables (`§3b`, `CRITICAL`) stay intact** — including full `R##` tables on Project Mode runs.
3. **Mid-chat safety habits stay intact** — `20_documents.md` §2 `scratch/*.backup` copies, `30_artifacts.md` §2–§4 frontmatter/revision-history/per-edit `_artifacts_index.md` updates, and the 5-subfolder project scaffold (`docs/`, `scripts/`, `scratch/`, `data/`, `src/`) via `/create_project`, `/handoff`, `/eng_review`, and `/aar` are unchanged.
4. **Full Handoff History Is Preserved (`Zero-Loss Handoff Rule`)** — zero character caps, zero line caps, and zero automatic eviction of `Locked Decisions` or `Corrections`.
5. **Parked Word-export files remain untouched** (`scripts/export_to_word.py` and `reference/export_to_word.md` per `governance_handoff.md` `Do not:`).

---

## 6. Dependencies

1. **Explicit user approval** of this draft plan before editing any file listed in §3 (`AGENTS.core.md` §4).
2. **UI plugin check:** Verify `[agent-governance](customization://agent-governance)` is enabled on Antigravity's Customizations page so `rules/AGENTS.md` loads live.
3. **Outside-sandbox deploy step (`BypassSandbox: true`):** When applying the approved changes, `python scripts/deploy_LLM_contract.py` and `python scripts/deploy_LLM_contract.py --check` write to `~/.gemini/GEMINI.md`, `~/.gemini/config/plugins/agent-governance/`, `~/.gemini/config/skills/`, `~/.claude/`, and `~/.codex/`, requiring one announced `BypassSandbox: true` run.
4. **Second-machine sync (`60_multi-agent.md` §8):** After committing and pushing on this machine, run `git pull && python scripts/deploy_LLM_contract.py && python scripts/deploy_LLM_contract.py --check` on the other machine.

---

## 7. Risks — What This Could Break & Mitigations

| Risk | What Could Break | Mitigation Built Into `v02` |
|:---|:---|:---|
| **R1. Plugin `agent-governance` toggled off in UI** | Shrinking `~/.gemini/GEMINI.md` to a 1-line pointer leaves no rules loaded if `agent-governance` is disabled in `~/.gemini/config/config.json` | Check `[agent-governance](customization://agent-governance)` during rollout and confirm `<RULE[...\plugins\agent-governance\rules\AGENTS.md]>` appears in `<user_rules>` |
| **R2. Deferring `_artifacts_index.md` read at startup** | An agent creates a duplicate artifact because it skipped reading `_artifacts_index.md` at `R1` | `30_artifacts.md` §4 still **requires** reading and updating `_artifacts_index.md` before creating, renaming, promoting, or editing any artifact in `docs/` |
| **R3. Deferring repo-wide `@me` grep at startup** | An unanswered `@me` HTML comment sits in a file the current run never opens | If a run does not touch that file, `N8` (one concern per run) would not edit an unrelated file anyway; any file opened for editing is checked in full (`20_documents.md` §1/§5) and checked again by `validate_pass.py` |
| **R4. Stale split files in `plugins/agent-governance/rules/` or repo-root `AGENTS.md`** | Old `AGENTS.core.md` / `10..60.md` plugin copies linger or repo-root `AGENTS.md` double-loads `2×` | `build_agents.py` writes `AGENTS.built.md` (`git rm AGENTS.md`), and `deploy_LLM_contract.py` prunes retired plugin split files alongside `RETIRED_SKILLS` and checks their absence via `--check` |
| **R5. `validate_pass.py` `PUNCT` / `MARKERS` false failures** | Deduplicating `rules/*.md` or quoting `[DECISION NEEDED]` inside backticks triggers `PUNCT` or `N5` failures | Update `validate_pass.py` + `tests/test_validate_pass.py` **first** to strip fenced/inline code before `MARKERS` / `@me` checks and exempt `NO_CLAIM_LINT` rule files from `PUNCT` decrease checks |

---

## 8. How `v8.2` Will Be Verified (Upon Approval)

1. **Unit tests:** `python -m unittest discover -s tests -v` → all existing + new backtick/fence `MARKERS`, `@me`, and `NO_CLAIM_LINT` tests pass (`OK`).
2. **Build & byte-budget gate:** `python scripts/build_agents.py && python scripts/build_agents.py --check` → `AGENTS.built.md up to date` with byte count `< 24,000` bytes (under both `24,000` B Antigravity cap and `32,768` B Codex cap).
3. **Pass validator:** `python scripts/validate_pass.py` → `0 FAIL, 0 WARN`.
4. **Cross-tool deployment check:** `python scripts/deploy_LLM_contract.py && python scripts/deploy_LLM_contract.py --check` → `All installed copies match the repo` (confirming `~/.gemini/config/plugins/agent-governance/rules/AGENTS.md` is installed and retired plugin split files + `kickoff_eng_review` are absent).
5. **Live cold-start timing test:** Open a fresh Antigravity conversation in a project workspace and check via `<user_rules>` and `transcript.jsonl` timestamps that:
   - `<RULE[...\plugins\agent-governance\rules\AGENTS.md]>` loads once (`1×`) in `<user_rules>` with **zero `<truncated ...>` tag**,
   - Project Mode startup runs only bare `git status --short` + `_handoff.md` (`<= 2` calls, zero outside-workspace rule `read_file` calls).

---

## Revision history

| Version | Date | Tool | R## | Change |
|---|---|---|---|---|
| 01 | 2026-11-24 | antigravity | R3 | Created — DRAFT ONLY (unapplied, awaiting user approval) Contract v8.2 chat-startup slim-down plan |
| 02 | 2026-11-24 | antigravity | R7 | Revised (DRAFT ONLY) — incorporated `R4` gap audit, `R5.2` Efficiency & Simplification subagent findings (Option A: `AGENTS.built.md` to prevent `2×` path-dedup load, 1-line `GEMINI.md` pointer, 0%-guardrail-loss duplicate removal, `§3a` `REQUIRED` weight, bare `git status --short`, `validate_pass.py` `PUNCT`/`MARKERS` fixes, `aar`/`create_project` description trim, `49+6=55` plugin skill fix, `eng_review` alignment), and the user's **Zero-Loss Handoff Rule** (no char/line caps, no auto-archiving, `file:line` links, permanent decisions only) |
| 03 | 2026-11-30 | antigravity | R5 | Applied (`status: active`) — rolled out Contract v8.2 (`22,715 B` `AGENTS.built.md`) combined with `docs/governance_git-conflicts_review.md` `A1`–`A4`, `rules/70_coding.md` (Ponytail items), and 1-line `70_coding.md` pointers in `/eng_review`, `/audit_code`, and `/fix_code` |
