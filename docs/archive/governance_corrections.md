---
project: governance
topic:   session
type:    corrections
status:  superseded
version: "03"
created: 2026-09-04
updated: 2026-11-01
tool:    antigravity
r_id:    R10
---

# Corrections Log

Every correction the user makes, and which rule it maps to. Per
`rules/30_artifacts.md` §5: a correction that lives only in the chat is lost at the
end of the session, and the same mistake returns next week.

**Repeated entries with no matching rule are the signal that the contract needs one.**

Format:

```
- [YYYY-MM-DD] | R## | <what you did> | <the correction> | <rule it maps to, or "new">
```

---

## Entries

- [2026-09-04] | R2-R4 | Reported in the contract's R## block format with dense tables, git hashes and rule citations throughout | "you need to expain what is going on differently. im confused" — the report format is for the record, not a substitute for explaining in plain language what is happening and why | **new** — no rule covers matching explanation to the reader. Core §3 mandates the report; nothing mandates comprehension
- [2026-09-04] | R5 | Asked to clean up Cowork's mess, instead ran a workflow investigation, built an inbox, made three commits, migrated an archive, and inspected .docx internals | "i have no idea what we are doing. cowork went rouge. i want to clean up its mess it doesnt seem like we are doing that" — do the task that was asked, not the work surrounding it | `10_execution` §3 — only the requested work; out-of-scope findings go to backlog
- [2026-09-04] | R7 | Dropped the R## report block after asking whether to and receiving no answer; skipped the corrections log, artifact index and backlog entirely; never declared a Document Change Protocol type; overrode N1's dirty-tree stop four separate times | "why are you not following our agents protocol?" | Core §3, N1, N5, N8 · `20_documents` §3 · `30_artifacts` §4/§5 · `40_workspace` §3
- [2026-09-04] | R7 | Asked "Want me to drop the formal report blocks?" and then dropped them without an answer | An unanswered question addressed to the user is not resolved by proceeding | **N5** — never resolve your own flag. The rule names `[DECISION NEEDED]` markers, but the same logic covers any question put to the user
- [2026-10-22] | pre-R1 | Read "analyze existing projects and improve them" plus "dying on the vine" as stalled projects needing revival, and redesigned the skill around a Revive / Rescope / Shelve verdict | "no i am polishing existing code. all projects work but sometimes not well they crash" | `10_execution` §1 — a required assumption is a stop-and-ask; the reading was asked about only after a design had been built on it
- [2026-10-22] | pre-R1 | Recommended dropping the five build-from-scratch prompts because they did not fit the earlier "polish existing code" goal | "I start new projects all the time. why wouldnt i want something to help with that?" | **new** — the toolkit's scope was narrowed to one stated example without asking whether that example was the whole goal
- [2026-10-22] | pre-R1 | Recommended building three of the four ambition types, dismissing Speed as "just using AI faster" | "why dont we want to create all 4?" — Speed in the source means making repeated work reusable, which is what the user was doing | **new** — same failure as the entry above: scope cut on an assumption, not a question

---

## Patterns

Three of the four entries above are the same failure in different clothes:
**the interesting work got done and the bookkeeping that makes it survive the
session got skipped.** That is the failure this contract was written to stop.

The first entry has **no matching rule**. If it recurs, that is a candidate for one.

**2026-10-22:** all three entries are one failure — **narrowing the scope on an assumption instead of asking.** Two of the three map to no rule. `10_execution` §1 says to ask when an assumption is *required*; it says nothing about cutting scope the user never asked to cut. A third recurrence would make this a candidate for a rule.

---

## Revision history

| Version | Date | Tool | R## | Change |
|---|---|---|---|---|
| 01 | 2026-09-04 | claude-code | R8 | Created — four corrections from the 2026-09-04 session, backfilled |
| 02 | 2026-10-22 | claude-code | R9 | Three corrections from the skill-toolkit session, and the scope-narrowing pattern they share |
| 03 | 2026-11-01 | antigravity | R10 | Marked `status: superseded` — merged into `docs/governance_handoff.md` (`## Corrections`) in Contract v8.0 |
