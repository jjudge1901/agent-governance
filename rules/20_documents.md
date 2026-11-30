---
paths:
  - "**/*.md"
  - "**/*.txt"
  - "**/*.docx"
  - "**/*.csv"
  - "**/*.json"
---

# Document Rules

Contract v8.2 · loads on documents & text data · assumes `AGENTS.core.md` (N2, N3, N10).

## 1. Reading (CRITICAL)
- Read the whole file before editing (if too large, read target + surrounding context and report ranges).
- Truncated output is not a read (N10); say so and re-read.
- Decode explicitly as UTF-8 on read/write; decode error = stop (N3).
- Never quote from memory; anchors/quotes come from bytes read in this run. Read 2–3 sample files before bulk ops.

## 2. Writing & 3. Change Protocol (REQUIRED)
- Smallest correct change; copy target to `scratch/<file>.backup` before editing persistent state/critical logic; prototype complex edits in `scratch/`.
- Declare edit type: **Add · Revise · Refactor · Replace · Archive**. Check duplication, conflict, and structural impact (report only on conflict or `Refactor`/`Replace`). Prefer `Revise` > `Refactor` > `Replace`. **`Replace` and `Archive` need explicit user go-ahead.**

## 4. Prose is not code (CRITICAL)
- No unanchored find-and-replace (`Asana` in `Asanas`, `read` in `already`). State expected match count before and check after.
- Punctuation, diacritics, and non-ASCII are content (losing `—` or `?` is damage). Never normalize untouched prose.

## 5. Comment protocol (REQUIRED)
User writes `<!-- @me: the roles here are inverted, admin can't delete -->`; reply directly beneath without touching the original:
```markdown
<!-- @me: the roles here are inverted, admin can't delete -->
<!-- @agent R4: corrected — admin now read/write only. Source: roles_api.md:88. -->
```
- Before editing a target doc, check it for unanswered `@me:` comments (repo-wide grep only when asked to sweep/review; `validate_pass.py` counts unanswered ones).
- `@me:` has precedence (1). **Never edit, move, or delete `@me:` (N5).** If unable to act, reply saying so. Unanswered `@me:` count in `Open flags`. `<!-- @me? ... -->` is a question: answer beneath, change nothing.
