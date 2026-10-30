---
project: governance
topic:   handoff-protocol
type:    plan
status:  draft
version: "01"
created: 2026-10-30
updated: 2026-10-30
tool:    antigravity
r_id:    R22
---

# Unified Single-File Handoff Protocol — Staged Plan for Contract v8.0

## 1. Objective and Origins

This plan stages the exact specification, contract diffs, validator updates, and `/handoff` skill definition for the **Contract v8.0** rollup. It synthesizes two external workflows with empirical findings from `agent-governance` (`docs/governance_edit-latency_review.md` and `docs/governance_corrections.md`):

1. **Video #1 — Intra-Session Compaction Continuity ([Dylan Davis, *ChatGPT & Claude Quietly Forget Mid-Task. One File Fixes It*](https://www.youtube.com/watch?v=Qta08CEKlnQ)):**
   - Long-running conversations silently compress older turns into a summary that keeps *what* you are working on but drops *why* decisions were made, *which* options were rejected, and *why* the user corrected the agent.
   - Logging one dense line per settled decision (`what + why | ruled out + why`) and one dense line per correction (`what you did | correction + why | rule`) immediately when they happen—and re-reading that file at session start and after compaction—prevents silent regression.
2. **Video #2 — Cross-Tool & Round-Trip Blocker Handoffs ([Paul J Lipsky, *The 7 ChatGPT Work Skills I Use Every Day*](https://youtu.be/Dkdgut6i2xY), Chapter 4 `Handoff` at `7:39–8:53`):**
   - A handoff between tools (or when bouncing a stuck problem to a second AI and back) requires five elements: (1) project `Goal`, (2) what is done (`State`), (3) decisions made (`Locked Decisions`), (4) `Files` or links needed, and (5) `Next step` (plus `Blocked by` and `Do not`).
   - Packaging the workflow as an on-demand `/handoff` skill alongside the standing contract rules lets the user trigger a clean checkpoint at any moment.

---

## 2. Canonical File Format (`docs/{project}_handoff.md`)

Every project under `~/.gemini/projects/<project>/` maintains a single continuity file at `docs/{project}_handoff.md` with three sections and **no artificial line cap**:

```markdown
# {project} — Handoff

## Current State — R## · YYYY-MM-DD HH:MM · <tool>
Goal:       <one-sentence project or task objective>
State:      <where work actually stands, with N4 command/output evidence>
Files:      <key repo files and links the next session must read first>
Next step:  <the single concrete next action>
Blocked by: <open flags, 3-strike blocker details, or none>
Do not:     <anything the next agent must not touch, and why>

## Locked Decisions
- [YYYY-MM-DD] | R## | <what was decided and why> | <what was ruled out and why>

## Corrections
- [YYYY-MM-DD] | R## | <what you did> | <the correction and reason given> | <rule ID or "new">
```

### Operational Safeguards (Locked in `R16`–`R21`)

1. **Four-Trigger Session Lifecycle (`rules/60_multi-agent.md` §6–§7):**
   - **Start of session (`R1`):** Read `docs/{project}_handoff.md` before acting (`Current State`, `Locked Decisions`, and `Corrections`). Check `Locked Decisions` before asking any question (`AGENTS.core.md` §2).
   - **Mid-session (immediate append):** When a design choice, scope boundary, or rejection is settled, append 1 line to `## Locked Decisions` in that same run. When the user corrects you, append 1 line to `## Corrections` before continuing. Under N8, logging a run's own decision or correction is part of that run's concern.
   - **Post-compaction / truncation:** Re-read `AGENTS.core.md` and `docs/{project}_handoff.md` before the next edit.
   - **On stop, 3-strike blocker (`10_execution.md` §3), or tool switch:** Overwrite `## Current State` in place with current system time (`date +"%F %H:%M"` or `Get-Date -Format "yyyy-MM-dd HH:mm"`) and commit (`60_multi-agent.md` §2).
2. **Exemption from Per-Append Ceremony (`rules/30_artifacts.md` §2–§4):**
   - `docs/{project}_handoff.md` is registered once in `docs/{project}_artifacts_index.md` on creation.
   - Routine updates (`Current State` overwrites and 1-line appends to `Locked Decisions` or `Corrections`) do **not** bump frontmatter `version:`, do **not** append rows to `## Revision history`, do **not** require `scratch/` backup copies, and do **not** trigger a second-file edit to `{project}_artifacts_index.md`. Git history (`git log -p docs/{project}_handoff.md`) is its audit trail.
3. **No 100-Line Cap (`R19`):**
   - `read_file` reads 800 lines (`46,080` bytes) in one call. A hard 100-line cap incentivizes agents to delete or summarize older decisions and corrections (violating N3/N5). In-place `Current State` replacement plus 1-line-per-entry formatting keeps the file compact without destructive pruning.

---

## 3. Staged Contract Edits for v8.0 (`<= 32,768` Bytes in `AGENTS.md`)

Current `AGENTS.md` size in v7.8 is **`32,747 / 32,768` bytes** (`21 bytes` headroom, checked via `python scripts/build_agents.py --check`). Merging `30_artifacts.md` §5 and §6 and tightening `60_multi-agent.md` §6–§7 achieves a **net byte reduction (~150 bytes saved)** while adding all new requirements.

### 3.1 `rules/30_artifacts.md` (`Refactor` — Merge §5 and §6, Renumber §7 → §6)

- **In §1 (`Naming`, lines 38–39):**
  - Replace:
    ```markdown
    **The topic field is optional for per-project singletons** — `{project}_corrections.md`
    (§5) and `{project}_handoff.md` (§6). Everything else carries all three fields.
    ```
  - With:
    ```markdown
    **The topic field is optional for `{project}_handoff.md` (§5).** Everything else carries
    all three fields.
    ```
- **In §5 and §6 (lines 105–145):** Merge into a single **§5. Project handoff: state, decisions, and corrections (REQUIRED)**:
  ```markdown
  ## 5. Project handoff: state, decisions, and corrections (REQUIRED)

  Work moves across sessions, compactions, and tools (`Antigravity`, `Claude Code`,
  `Codex`). Each project keeps one live continuity file: `docs/{project}_handoff.md`.
  Register it once in `{project}_artifacts_index.md`; routine updates are exempt from
  §2–§4 frontmatter bumps, revision-history rows, `scratch/` backups, and index edits
  (`git log` is its history).

  ```
  ## Current State — R## · YYYY-MM-DD HH:MM · <tool>
  Goal:       <one-sentence project or task objective>
  State:      <where work actually stands, with N4 evidence>
  Files:      <key files and links the next session must read first>
  Next step:  <the single concrete next action>
  Blocked by: <open flags, 3-strike blocker details, or none>
  Do not:     <anything the next agent must not touch, and why>

  ## Locked Decisions
  - [YYYY-MM-DD] | R## | <what was decided and why> | <what was ruled out and why>

  ## Corrections
  - [YYYY-MM-DD] | R## | <what you did> | <the correction and why> | <rule or "new">
  ```

  - **Start of any run (`R1`) and after compaction:** Read `{project}_handoff.md` first.
    If `Next step` conflicts with the user's prompt, ask (core §2).
  - **During a run:** Append 1 line to `Locked Decisions` when a decision is settled,
    and 1 line to `Corrections` before continuing whenever the user corrects you.
    Repeated `"new"` corrections signal a missing contract rule.
  - **Before stopping, hitting a 3-strike blocker, or switching tools:** Overwrite
    `Current State` in place using the system clock (`date +"%F %H:%M"`).
  ```
- **Renumber §7 (`Versioning`) to §6.**

### 3.2 `rules/60_multi-agent.md` (`Revise` — §4 Shared Carve-Out and §6–§7 Lifecycle)

- **In §4 (`Whoever started a file keeps editing it`, lines 40–46):** Add:
  `Shared continuity files (docs/<project>_handoff.md, docs/<project>_artifacts_index.md, backlog.md) are updated by whichever tool is active.`
- **In §6 (`One task per session`, lines 63–70) and §7 (`Write a handoff whenever you stop`, lines 71–79):**
  - Update §6 line 69 to:
    `After any truncation or summarisation, re-read AGENTS.core.md and docs/<project>_handoff.md before the next edit.`
  - Update §7 to reference `30_artifacts.md` §5 (`Goal / State / Files / Next step / Blocked by / Do not` + immediate `Locked Decisions` and `Corrections` appends) and include mid-task 3-strike blocker handoffs between tools.

### 3.3 `rules/40_workspace.md` (`Revise` — §1 Scaffold)

- Add `docs/<project>_handoff.md` to the new-project scaffold in §1 alongside `docs/<project>_artifacts_index.md` and `backlog.md`.

### 3.4 `AGENTS.core.md` (`Revise` — N8 Bookkeeping Note and Version Bump)

- Bump header version to `8.0` (when the full v8.0 rollup is applied).
- In **N8 (`One concern per run`)**, append: `Logging a run's own decisions or corrections in {project}_handoff.md is part of that concern.`

### 3.5 `scripts/deploy_LLM_contract.py` (`Revise` — Global Pointer Block)

- In `WHEN["30_artifacts.md"]`, update `"naming or creating any artifact"` to `"naming, creating, or updating any artifact or handoff"`.
- In `gemini_block()`, mention `docs\<project>_handoff.md` alongside `<project>_artifacts_index.md` so Antigravity reads both on cold start.

### 3.6 `scripts/validate_pass.py` (`Revise` — Punctuation Exemption & Schema Lint)

- **Exempt `*_handoff.md` from `PUNCT` count-decrease failures (lines 118–122):**
  Overwriting `## Current State` in place changes the number of em dashes (`—`) and question marks (`?`) relative to `HEAD`. Skip the `PUNCT` loop when `path.endswith("_handoff.md")` (while keeping `MOJIBAKE`, `NUL`, `MARKERS` N5, and user-comment checks active).
- **Schema check on modified `*_handoff.md` files:**
  When `path.endswith("_handoff.md")`, verify presence of `## Current State`, `Goal:`, `State:`, `Files:`, `Next step:`, `Blocked by:`, `Do not:`, `## Locked Decisions`, and `## Corrections`.

---

## 4. Staged `/handoff` Skill Specification (`skills/handoff/SKILL.md`)

When built in a dedicated skill pass (installed to `~/.claude/skills/handoff/SKILL.md` and `~/.gemini/config/skills/handoff/SKILL.md`), `/handoff` executes four deterministic steps:

1. **Locate or create `docs/{project}_handoff.md`** in the active project repository.
2. **Audit the current session since the last handoff update:**
   - Append any unlogged settled decisions to `## Locked Decisions` (`- [YYYY-MM-DD] | R## | <decision + why> | <ruled out + why>`).
   - Append any unlogged user corrections to `## Corrections` (`- [YYYY-MM-DD] | R## | <what you did> | <correction + why> | <rule ID or "new">`).
3. **Overwrite `## Current State`** in place with current system timestamp (`R## · YYYY-MM-DD HH:MM · <tool>`) and all 6 keys (`Goal`, `State` with N4 evidence, `Files`, `Next step`, `Blocked by`, `Do not`).
4. **Run `python scripts/validate_pass.py` and `git status --short`**, then output a 2-line copy-paste prompt for the receiving tool:
   `Work on C:\Users\<user>\.gemini\projects\<project>\. Read docs/<project>_handoff.md and execute its Next step.`

---

## 5. Verification Checklist for v8.0 Application

- [ ] `python scripts/build_agents.py` → `AGENTS.md` generated and `<= 32,768` bytes.
- [ ] `python scripts/validate_pass.py` → `0 FAIL` (including after an in-place `Current State` edit on `docs/governance_handoff.md` with fewer `—` or `?` than `HEAD`).
- [ ] `python scripts/deploy_LLM_contract.py` and `python scripts/deploy_LLM_contract.py --check` → `All installed copies match the repo.`

---

## Revision history

| Version | Date | Tool | R## | Change |
|---|---|---|---|---|
| 01 | 2026-10-30 | antigravity | R22 | Created — staged unified single-file handoff specification (`docs/{project}_handoff.md`), net-zero-byte contract diffs for v8.0, `validate_pass.py` punctuation exemption + schema check, and `/handoff` skill spec |
