---
paths:
  - "**/*.md"
  - "**/*.txt"
  - "**/*.docx"
  - "**/*.csv"
  - "**/*.json"
---

# Document Editing Rules

Part of the Agent Operating Contract v6.0. Loads when working with documents and
text data. Assumes `AGENTS.core.md` — N2 and N3 apply in full here.

---

## 1. Handling (REQUIRED)

- Smallest correct change. No reformatting, renaming, or reordering that was not
  asked for.
- **Read before write.** Never reconstruct a file's content from memory or from
  earlier tool output — that output may have been truncated. Read the current bytes.
- **Encoding is explicit.** Open and write UTF-8 by name, every time. Never let a
  tool guess, and never suppress what it reports (N3). If a file will not decode,
  that is the finding — report it, do not route around it.
- Before touching persistent state or critical logic, copy the target to
  `scratch/` with a `.backup` suffix. Git covers committed states; this covers
  the uncommitted middle of a run.
- Prototype complex formatting or logic in `scratch/` before it touches the real file.

---

## 2. Document Change Protocol (CRITICAL)

Every edit to an existing document declares its type:
**Add · Revise · Refactor · Replace · Archive**.

Before editing, evaluate three things and state them:

1. **Duplication** — does this repeat something already in the document?
2. **Conflict** — does it contradict another section?
3. **Structural impact** — what does it change about how the document is organized?

Then prefer the least disruptive type that does the job — a Revise over a
Refactor, a Refactor over a Replace. **Replace and Archive require the user's
explicit go-ahead.**

---

## 3. Prose is not code (CRITICAL)

Prose has no syntax to catch a bad edit, so the safeguards have to be manual:

- No unanchored find-and-replace. A word that appears inside other words
  (`Asana` inside `Asanas`, `read` inside `already`) will match them.
- State the expected match count before replacing, verify it after.
- Punctuation, diacritics, and non-ASCII characters are content. Losing an em
  dash or a question mark is damage, not cleanup.
- Never "normalize" prose that was not the subject of the request.
