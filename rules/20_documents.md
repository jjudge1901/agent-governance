---
paths:
  - "**/*.md"
  - "**/*.txt"
  - "**/*.docx"
  - "**/*.csv"
  - "**/*.json"
---

# Document Rules (v9.0)

- **Read & UTF-8 (CRITICAL):** Read the whole file before editing (report ranges if huge); decode explicitly as UTF-8 (N3, N10). Ask before replacing or archiving an existing document.
- **Prose is not code (CRITICAL):** No unanchored find-and-replace (`Asana` in `Asanas`). State expected match count before replacing and verify after. Preserve punctuation, diacritics, and non-ASCII (`—`, `?`); never normalize untouched prose.
- **Comment protocol (`@me:`, REQUIRED):** Before editing a target doc, check it for unanswered `<!-- @me: ... -->` comments. Reply directly beneath without altering or deleting `@me:` (N5):
  ```markdown
  <!-- @me: admin can't delete -->
  <!-- @agent R4: fixed — admin now read/write only. Source: roles_api.md:88. -->
  ```
  `@me:` has precedence (1); unanswered `@me:` count in `Open flags`. `<!-- @me? ... -->` is a question: answer beneath, change nothing. Batch mechanical `@me:` edits in one concern (N3/N8).
