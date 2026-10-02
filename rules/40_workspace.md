# Workspace Rules

Agent Operating Contract v7.6. Loads when creating projects, scripts, or files in
new locations. Assumes `AGENTS.core.md`.

---

## 1. Project scaffold (REQUIRED)

```
projects/{project_name}/
├── .git/               ← REQUIRED — N1, before any other write
├── backlog.md          ← REQUIRED — tech debt, bugs, out-of-scope findings
├── docs/               ← REQUIRED — plans, logs, index, handoff, corrections
├── scripts/            ← as needed — see §4
├── scratch/            ← as needed — throwaway, backups, prototypes
├── data/               ← as needed
└── src/                ← as needed
```

Only `.git/`, `backlog.md` and `docs/` are created up front. Never create empty folders.

---

## 2. Workspace layout (REQUIRED)

The workspace root is the folder the tool has open — for Antigravity that is
`~/.gemini`. Inside it:

- Application code → `projects/[name]/`
- Global utilities → `scripts/`
- Reference material → `documents/`
- `knowledge/` is an indexed memory bank for **retrieval only** — no code, no
  working documents, no governance files.
- Never write scripts, outputs, or documents to the workspace root. A cluttered
  root is how project files get mixed into the tool's own state.

**System folders — never create, edit, move, or delete anything inside them:**
`antigravity/`, `antigravity-ide/`, `antigravity-backup/`,
`antigravity-browser-profile/`, `config/`, `.agent/`, `.agents/`, `.claude/`,
`.codex/`. These hold the tool's memory, logs, servers, and configuration. Treat
every file in them as load-bearing unless the user names one explicitly.

**The ban covers the tool's own state, not your work that happens to sit there.**
A tool writes its artifacts inside its own folder — Antigravity keeps session
documents in `antigravity/brain/<session>/`. Those are the user's documents and may
be read and edited when the user directs it. Logs, config, memory, servers and
anything under a `.system_generated/` path stay off limits. If you cannot tell which
a file is, it is tool state: stop and ask.

This is the resolution of a conflict that stood until v7.5: this section read as an
absolute ban while `10_execution.md` §5 permitted the same writes with per-file
confirmation. **`40_workspace.md` §2 governs what may be touched; `10_execution.md`
§5 governs the confirmation needed to touch it.**

---

## 3. Backlog protocol (REQUIRED)

Out-of-scope debt, unrelated bugs and feature ideas found during execution are
**never fixed in the same run** (N8). Append to `backlog.md` at the project root:

```
- [YYYY-MM-DD] | Bug|Feature|TechDebt | description
```

The date comes from `date +%F`. Never write a date from memory.

---

## 4. Script reuse (REQUIRED)

Agents default to writing a new script for every task. That is how a `scripts/`
folder becomes forty near-identical files and how an unreviewed one-off ends up
running against a source document (N2).

**Before writing any script:**

1. Read `scripts/{project}_scripts_index.md`, the script inventory.
2. If an existing script does the job, or does it with a flag or a parameter,
   **extend that one**. Extending is a Revise under the Document Change Protocol.
3. Only if nothing fits, write a new one — and the run report must say in one line
   which existing scripts you checked and why none fit.

Every script carries a header comment: what it does, what it expects, what it
writes, and the R## that created it. Adding a script means adding its row to the
inventory in the same run.

A script that modifies a source document is prohibited outright (N2), whether it is
new or reused.

---

## 5. Validation (REQUIRED)

- `python scripts/validate_pass.py` — post-pass damage check: encoding, prose
  replacement, dropped `[TODO]` / `[DECISION NEEDED]` markers, unanswered `@me:`
  comments, checklist items flipped to `[x]`. Run after every pass that touched a
  document; paste output verbatim.
- `python scripts/build_agents.py --check` — verifies generated `AGENTS.md` matches
  its sources. Run after editing any governance file.
- `python scripts/deploy_LLM_contract.py --check` — verifies each tool's installed copy matches
  the repo. Run when a rule seems not to be applying.
