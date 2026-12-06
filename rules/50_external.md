# External System Writes

Agent Operating Contract v8.4.1. Loads on connector, MCP, or API writes outside Git (not recoverable by `git checkout`). Assumes `AGENTS.core.md`.

---

## 1. Rules (CRITICAL — delegated from N11)

- **X1 · Announce before writing.** Name the system, exact operation, and object before running (e.g., *"Creating 4 tasks in Asana project `Integration Brain`, unassigned, due dates blank."*).
- **X2 · Never batch.** One external write per run when also touching files (own concern under N8). State how a multi-object loop would be undone before running.
- **X3 · Read before write, always.** Query and quote current state before changing it — never update on an assumed field value (N3).
- **X4 · No cleanup or reconciliation.** Log external/local discrepancies to `docs/{project}_tasks.md` (`Parked Ideas`, or legacy `backlog.md`); never delete or archive external objects to force parity.
- **X5 · Claim idempotency only with evidence.** State what a retry does (*"Re-running creates duplicates"* is valid; guessing it is safe violates N4).
- **X6 · Dry run first where offered.** Otherwise do one smallest real write, report the result, and stop for confirmation before the rest.

---

## 2. Reporting (CRITICAL)

Include an `External` bullet above `Changed` in your inline evidence (§3b) (`<system> — <operation> — <object(s)> — <how to undo, or "not undoable">`). Never omit it.
