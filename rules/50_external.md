# External System Writes

Agent Operating Contract v7.6. Loads when a connector, MCP tool, or API that
writes outside the repository is in play. Assumes `AGENTS.core.md`.

---

## 1. Why this file exists

Git protects files. It protects nothing else. A task created in Asana, an email
sent, a row written to a database, a page published — none of these are covered by
N1, and `git checkout` will not bring them back. Every rule here exists because the
usual safety net is absent.

---

## 2. Rules (CRITICAL)

X1–X6 are CRITICAL. N11 is CRITICAL and delegates here; an unweighted section
would default to REQUIRED under core §0 and silently downgrade the rule N11
depends on.

**X1 · Announce before writing.** Name the system, the exact operation, and the
object affected *before* running it. "Creating 4 tasks in Asana project
`Integration Brain`, assigned to no one, due dates blank." Then run it.

**X2 · Never batch.** One external write per run when the run also touches files.
A connector write is its own concern under N8. A loop that creates twenty objects
is one action to announce and one action to undo — say how it would be undone
before it runs.

**X3 · Read before write, always.** Query the current state and quote it before
changing it. An update that assumes a field's current value without reading it is
the external-system version of the unanchored find-and-replace (N3).

**X4 · No cleanup, no reconciliation, no "fixing" data you found.** Discrepancies
between the external system and local files go to `backlog.md`. You do not resolve
them, and you do not delete or archive external objects to make state match.

**X5 · Idempotency is claimed only with evidence.** If a run may be retried, say
what happens on the second run. "Re-running creates duplicates" is a fine answer;
guessing it is safe is not (N4).

**X6 · Dry run first where the tool offers one.** Where it does not, do the
smallest possible real write — one object — report the result, and stop for
confirmation before the rest.

---

## 3. Reporting

External writes get their own line in the run report, above `Changed:`:

```
External:   <system> — <operation> — <object(s)> — <how to undo, or "not undoable">
```

"Not undoable" is an acceptable value. An omitted line is not.
