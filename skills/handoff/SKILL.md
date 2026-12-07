---
name: handoff
description: Packages current project state, settled decisions, user corrections, and promoted session artifacts/mockups into docs/{project}_handoff.md and docs/, then outputs a copy-paste resume prompt. Use when ending or archiving a session, switching between Antigravity, Claude Code, or Codex, or handing a 3-strike blocker to another tool and back. Not for interactive post-mortem interviews or root-cause analysis (use /aar).
argument-hint: "[blocker | resolved]"
---

You are executing a **Project Handoff**. Update or create the project's single continuity file (`docs/{project}_handoff.md`) by running all passes **in order**. Do not summarize only in chat — what is not written to `docs/{project}_handoff.md` is lost at compaction or tool switch.

| Input | Mode |
|---|---|
| No argument, or `"end session"` | **Session Handoff** — checkpoint current state, decisions, and corrections before pausing or closing the chat. |
| `"blocker"`, or after a 3-strike stop (`10_execution.md` §3) | **Round-Trip Blocker Handoff** — package the exact failure, what was tried, and files needed so a second tool can resolve the blocker and hand back. |
| `"resolved"`, or after fixing another tool's blocker | **Return Handoff** — record the fix with command evidence (`N4`) and set `Next step:` back to the primary task. |

---

## Pass 1 — Locate & Read Continuity State 📂

1. Identify the active project root (`~/.gemini/projects/<project>/`) and target `docs/{project}_handoff.md`.
2. Run a system clock command (`date +"%F %H:%M"` or `Get-Date -Format "yyyy-MM-dd HH:mm"`) to get the real timestamp — never guess the date or time from memory.
3. If `docs/{project}_handoff.md` already exists, read the entire file first (`20_documents.md` §1) so existing `## Locked Decisions` and `## Corrections` are preserved verbatim, and read `docs/{project}_tasks.md` if present (read `docs/{project}_artifacts_index.md` only if the project maintains one).
4. **Missing git or continuity files (no passive retrofit):**
   - If the folder is **not yet a git repository** (or lacks `docs/<prefix>_handoff.md`), run the secrets-safe minimal checkpoint:
     `python ~/.gemini/scripts/validate_pass.py --init <project-path> --minimal-handoff`
     This writes/updates `.gitignore`, runs `git init -b main` if needed, creates `docs/<prefix>_handoff.md`, and stages **ONLY** `.gitignore` and `docs/<prefix>_handoff.md` (never `git add .`). Set `Next step:` to `/upgrade_project`.
   - If the folder **is already a git repository** with legacy docs but lacks `docs/<prefix>_spec.md` or `docs/<prefix>_tasks.md`, update `docs/<prefix>_handoff.md` only and point `Next step:` to `/upgrade_project` — never drop blank starter templates next to legacy files.

---

## Pass 2 — Unpromoted Session Artifact Sweep 🧹

Before modifying `docs/{project}_handoff.md` or overwriting `## Current State`, check whether this chat produced keeper outputs that have not yet been promoted into git-tracked `docs/` (making chat archiving lossless without tracking fragile local Chat IDs):

1. Inspect all three session-output sources against `docs/` (and `docs/{project}_artifacts_index.md` if maintained):
   - **Session folder (`~/.gemini/antigravity/brain/<conversation-id>/`, when in Antigravity):** user-created files, **excluding** `.system_generated/` and `browser_sandbox/`.
   - **Inline `generative_ui` HTML mockups:** interactive HTML/SVG widgets rendered inline in the chat that have not yet been saved under `docs/mockups/`.
   - **Project `scratch/` deliverables (`~/.gemini/projects/<project>/scratch/`):** deliverables created in `scratch/`, **excluding** `.gitkeep` and `*.backup` safety copies (`20_documents.md` §2).
2. Never record local `<conversation-id>` or `antigravity/brain/...` paths in `docs/{project}_handoff.md` as the permanent home of keeper work (`60_multi-agent.md` §1, §8).
3. **If any unpromoted session outputs exist:** stop immediately (`AGENTS.core.md` §2 — never build past a question) and ask via native Markdown listing each candidate and its proposed repo destination (`docs/{project}_{topic}_{type}.md` for Markdown artifacts, or `docs/mockups/{project}_{topic}_mockup.<html|svg|png>` preferring single-file `.html`/`.svg` per `30_artifacts.md` §1):

### [DECISION NEEDED] Which session outputs should be promoted to `docs/` before archiving this chat?
- **A) (Recommended) Promote keepers & discard throwaways —** save approved keepers to `docs/` or `docs/mockups/`, add 1 row per keeper in `docs/{project}_artifacts_index.md` if the project maintains one (`Type` = `mockup` for visual mockups; non-`.md` mockups skip §2–§3 frontmatter and revision tables), link settled UI mockups in `## Locked Decisions`, and leave throwaways unpromoted.
- **B) Discard all as throwaways —** leave session-only outputs unpromoted (never deleting files inside `antigravity/brain/<conversation-id>/` per `N3` / `40_workspace.md` §2) and finish updating `docs/{project}_handoff.md`.
- **C) Other:** ________________________________________

4. **Once resolved (or immediately when zero unpromoted session outputs exist):** promote any approved keepers into `docs/` (and `docs/{project}_artifacts_index.md` if maintained), then proceed to Pass 3.

---

## Pass 3 — Append Unlogged Decisions & Corrections 📌

Audit the current conversation since the last handoff update and append any missing entries (1 single line per item, never multi-line prose):

1. **`## Locked Decisions`** — Append every design choice, scope boundary, or rejected option settled in this session (linking any settled UI mockups at `docs/mockups/{project}_{topic}_mockup.<html|svg|png>`):
   ```markdown
   - [YYYY-MM-DD] | R## | <what was decided and why, including docs/mockups/... link if applicable> | <what was ruled out and why>
   ```
2. **`## Corrections`** — Append every user correction or redirection from this session:
   ```markdown
   - [YYYY-MM-DD] | R## | <what you did> | <the correction and reason given> | <rule ID or "new">
   ```
3. **Decision Lifecycle (`30_artifacts.md` §5, Option 2+):** Never delete, reword, summarize, or auto-archive older rows in `## Locked Decisions` or `## Corrections` (`N3`, `N5`). When replacing an older decision, tag the old row `[SUPERSEDED by YYYY-MM-DD]` and append the new row at the bottom with `Supersedes [YYYY-MM-DD]`. Keep full `"what + why | ruled out + why"` and exact user quotes/examples, link `file:line` instead of pasting long shell commands or code blocks, and log only permanent decisions/constraints (skip temporary staging chores already in `git log`).

---

## Pass 4 — Overwrite `## Current State` In Place 🔄

Replace the `## Current State` block at the top of `docs/{project}_handoff.md` with the current run ID, system timestamp, tool name (`antigravity`, `claude-code`, or `codex`), and all six required keys:

```markdown
## Current State — R## · YYYY-MM-DD HH:MM · <tool>
Goal:       <one-sentence project or task objective>
State:      <where work actually stands right now, with inline `command → output` evidence for any completion claim (N4)>
Files:      <key repo files and links the next session or tool must read first>
Next step:  <the single concrete next action — if docs/{project}_tasks.md exists, point to its next [ ] ticket (T# or A#)>
Blocked by: <open [DECISION NEEDED] / [TODO] flags, 3-strike error + last good commit hash, or none>
Do not:     <anything the next agent must not touch, and why>
```

- **In Round-Trip Blocker mode:** `Blocked by:` must state (1) the three attempted commands, (2) the exact error output, and (3) the last good git commit hash (`10_execution.md` §3).
- **Routine update rule:** Updating `docs/{project}_handoff.md` does not bump frontmatter `version:`, add a `## Revision history` table row, or edit `docs/{project}_artifacts_index.md` on existing files — `git log` is its revision history.

---

## Pass 5 — Check & Output Resume Prompt ✅

1. Run `python ~/.gemini/scripts/validate_pass.py` and `git status --short -b`, and paste both outputs verbatim (`N4`).
2. Output a ready-to-paste **Resume Prompt** in a fenced code block so the user can start the next chat or switch tools in one copy-paste:

```text
Work on the project at ~/.gemini/projects/<project>/.
Check git status --short -b and read docs/<prefix>_handoff.md (governance_handoff.md in agent-governance) + docs/<prefix>_tasks.md (if present), then execute Next step (or run /upgrade_project if not yet on Contract v8.4.3, or /build_slice <T#> for the next queued ticket).
```

---

## Output Rules

1. **Evidence or `Unverified` (`N4`).** Never write that a step is complete in `State:` without the command and output beside it in backticks.
2. **Preserve history (`N3`, `N5`).** Overwrite only `## Current State`; strictly append to `## Locked Decisions` and `## Corrections`.
3. **End with the 1-line `R##` footer (`AGENTS.core.md` §3b).**
