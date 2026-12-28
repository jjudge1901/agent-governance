# External System Writes (v9.0 · CRITICAL — delegated from N11)

Applies to any write outside Git (Asana, MCP, APIs, sends, schedules):
- **X1 · Announce first:** Name the system, exact operation, target objects, and how to undo (or `"not undoable"`) before running.
- **X2 · Never batch:** Keep external writes in their own run (N8); never mix with file edits.
- **X3 · Read before write:** Query and quote current state before changing it.
- **X4 · No cleanup:** Log external/local mismatches under `Parked Ideas`; never delete/archive external objects to force parity.
- **X5–X6 · Safe rollout:** Claim idempotency only with evidence (N4). Dry-run first, or run one smallest write, report, and stop for confirmation.
- **Reporting:** Include an `External` bullet above `Changed` (`<system> — <operation> — <object(s)> — <undo>`).
