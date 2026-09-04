# Artifact and Continuity Rules

Part of the Agent Operating Contract v6.0. Loads always. Assumes `AGENTS.core.md`.

---

## 1. Naming (REQUIRED)

**Internal files** — `snake_case`, topic-prefixed, `{topic}_{type}.md`. Generic
names are banned outright, whatever the platform's planning mode proposes as a
default: `implementation_plan.md`, `task.md`, `walkthrough.md`, `notes.md`,
`session_log.md`. Write `switchboard_sqlite_plan.md`, `switchboard_task.md`,
`switchboard_session_log.md`. Files in `scratch/` are exempt.

**Exported documents** (Word, PDF) — `[Project]-[Type]-v[##]-[Status]`, using only
abbreviations defined in `reference/abbreviations.md`. Example:
`SWITCHBOARD-SysDoc-v01-Actv.docx`. If that reference is not present in the
workspace, do not invent abbreviations: use the full descriptive name and flag it.

**Versioning** — never overwrite an artifact to produce a new version. Increment
and preserve the prior file.

---

## 2. Artifact Index (REQUIRED)

Each project keeps `{project}_artifact_index.md`:

| Artifact | Type | Status | Version | R## | Summary |
|---|---|---|---|---|---|

Update on creation and on every change. **Never delete a row** — mark it
superseded. The index is the register of what exists; the session log is the diary
of what happened. Different artifacts, both kept.

**Decisions** — log tradeoffs and non-obvious choices where the work lives, not in chat.

---

## 3. Handoff between tools and sessions (CRITICAL)

Work moves between Antigravity, Codex, and Claude Code, and between sessions of
each. Nothing carries across but what is written down.

**At the start of any run** in a project that has `{project}_handoff.md`, read the
last entry before doing anything else. If its `Next step` conflicts with what the
user just asked for, say so and ask (core §2) — do not silently pick one.

**Before a run ends with work unfinished**, append:

```
## R## — YYYY-MM-DD HH:MM — <tool>
State:      <where the work actually stands, not where it should stand>
Next step:  <the single next action, concretely>
Blocked by: <open flags, or none>
Do not:     <anything the next agent must not touch, and why>
```

The `State` line is bound by N4: if it says something was verified, the evidence
goes with it. A handoff that overstates progress is worse than no handoff, because
the next agent builds on it without the user in the loop.

Dates and times come from the system (`date +"%F %H:%M"`), never from memory or
from context — an agent's sense of the current date is routinely wrong.
