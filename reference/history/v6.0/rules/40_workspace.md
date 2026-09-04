# Workspace Rules

Part of the Agent Operating Contract v6.0. Loads always. Assumes `AGENTS.core.md`.

---

## 1. Project scaffold (REQUIRED)

```
projects/{project_name}/
├── .git/               ← REQUIRED — N1, before any other write
├── backlog.md          ← REQUIRED — tech debt, bugs, out-of-scope findings
├── docs/               ← REQUIRED — plans, session log, artifact index, handoff
├── scripts/            ← as needed — includes validate_pass.py
├── scratch/            ← as needed — throwaway, backups, prototypes
├── data/               ← as needed
└── src/                ← as needed
```

Only `.git/`, `backlog.md`, and `docs/` are created up front. Do not create empty
folders.

---

## 2. Workspace layout (REQUIRED)

- Application code → `projects/[name]/`
- Global utilities → `scripts/`
- Reference material → `documents/`
- `knowledge/` is an indexed memory bank for **retrieval only** — no code, no
  working documents, and no governance files that need to be loaded as rules.
  A rule stored in `knowledge/` is not loaded by any tool and therefore binds
  nothing.
- Never write scripts or outputs to the workspace root.

---

## 3. Backlog protocol (REQUIRED)

Out-of-scope technical debt, unrelated bugs, and feature ideas discovered during
execution are **never fixed in the same run** (N8). Append to `backlog.md` at the
project root, in this exact format:

```
- [YYYY-MM-DD] | Bug|Feature|TechDebt | description
```

The date comes from `date +%F`. Do not write a date from memory.

---

## 4. Validation (REQUIRED)

`scripts/validate_pass.py` is the workspace validator. It compares the working
tree against git HEAD and fails on encoding damage, unanchored prose replacement,
dropped `[TODO]` / `[DECISION NEEDED]` markers, and checklist items flipped to
`[x]`. Run it after every pass that touched a document and paste its output
verbatim (execution rules §4).

`python scripts/build_agents.py --check` verifies that the generated `AGENTS.md`
still matches its sources. Run it after editing any governance file.
