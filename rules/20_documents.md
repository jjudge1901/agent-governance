---
paths:
  - "**/*.md"
  - "**/*.txt"
  - "**/*.docx"
  - "**/*.csv"
  - "**/*.json"
---

# Document Rules

Agent Operating Contract v7.6. Loads when working with documents and text data.
Assumes `AGENTS.core.md` — N2, N3 and N10 apply in full here.

---

## 1. Reading (CRITICAL)

Most document damage starts with a bad read, not a bad write.

- **Read the whole file before editing any of it.** If it is too large, read the
  region plus enough surrounding context to know what the edit touches, and say in
  the report which ranges you read.
- **Truncated output is not a read.** If a tool paginated, elided, or summarized,
  N10 applies: say so and re-read the range.
- **Decode explicitly.** UTF-8 by name, on read and on write. If a file will not
  decode, that is the finding — report it, never route around it (N3).
- **Never quote from memory.** A quotation in a report or an edit anchor must come
  from bytes read in this run.
- Before a bulk operation, read two or three representative files first. Patterns
  assumed from filenames are guesses.

---

## 2. Writing (REQUIRED)

- Smallest correct change. No reformatting, renaming, or reordering not asked for.
- Copy the target to `scratch/` with a `.backup` suffix before touching persistent
  state or critical logic. Git covers commits; this covers the middle of a run.
- Prototype complex formatting or logic in `scratch/` before it touches a real file.

---

## 3. Document Change Protocol (REQUIRED)

Every edit to an existing document declares its type:
**Add · Revise · Refactor · Replace · Archive**.

Before editing, evaluate and state three things:

1. **Duplication** — does this repeat something already in the document?
2. **Conflict** — does it contradict another section?
3. **Structural impact** — what does it change about how the document is organized?

Prefer the least disruptive type that does the job — Revise over Refactor,
Refactor over Replace. **Replace and Archive require the user's explicit go-ahead.**

---

## 4. Prose is not code (CRITICAL)

Prose has no syntax to catch a bad edit, so the safeguards are manual:

- No unanchored find-and-replace. A word that appears inside other words
  (`Asana` inside `Asanas`, `read` inside `already`) will match them.
- State the expected match count before replacing; verify it after.
- Punctuation, diacritics and non-ASCII characters are content. Losing an em dash
  or a question mark is damage, not cleanup.
- Never "normalize" prose that was not the subject of the request.

---

## 5. Comment protocol (REQUIRED)

Comments left in a document are chat. This is how the user talks to you inside the
work instead of in a session, and how a note left in one tool reaches another.

**The user writes:**

```markdown
<!-- @me: the roles here are inverted, admin can't delete -->
```

**You reply directly beneath it, and never touch the original:**

```markdown
<!-- @me: the roles here are inverted, admin can't delete -->
<!-- @agent R4: corrected — admin now read/write only. Source: roles_api.md:88. -->
```

Rules:

- **At the start of every run, and before editing any artifact, grep for `@me:`.**
  An `@me:` with no `@agent` reply beneath it is an unanswered instruction.
- An `@me:` comment carries the same authority as a chat message, scoped to where
  it sits. It is a user instruction under precedence (1), not a note.
- **Never edit, move, or delete an `@me:` comment.** It is the user's flag (N5).
  You add beneath it; they clear it.
- If a comment asks for something you should not do, reply beneath it saying so.
  Silence is not an answer.
- Unanswered `@me:` comments count in the `Open flags` line of the run report.
- `<!-- @me? ... -->` is a question, not an instruction: answer it beneath, change
  nothing.

HTML comments are used because they are invisible in rendered markdown, survive
every editor, and are greppable. `python scripts/validate_pass.py` counts
unanswered ones.
