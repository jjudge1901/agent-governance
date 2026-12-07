# Coding Rules

Contract v8.4.3 · loads on code, scripts, design · assumes `AGENTS.core.md`.

## 1. Minimization Ladder (REQUIRED)
Before writing code or adding a dependency, stop at the first step that fits:
1. **Does it need to exist?** Skip unrequested/speculative features (`10_execution.md` §3).
2. **Already in this codebase?** Reuse/extend existing helpers or scripts (`40_workspace.md` §4).
3. **Standard library?** Prefer built-in modules over external packages.
4. **Native platform/browser feature?** Prefer native OS, CLI, or HTML/CSS APIs over wrappers.
5. **Already-installed package?** Reuse existing deps; never add a new package for a few lines.
6. **One readable line?** Prefer direct expressions over boilerplate wrappers.
7. **Only then:** Write the minimum new code needed; check callers, tests, and exports first.

## 2. Naming & Error Defaults (REQUIRED)
- **Plain-English naming:** Name functions, variables, and files for what they do; avoid cryptic abbreviations or speculative abstractions.
- **Loud errors:** Fail fast with clear messages naming the failing input/path; never swallow exceptions or return fake fallbacks (`N3`).
