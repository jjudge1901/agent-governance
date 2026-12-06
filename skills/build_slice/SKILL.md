---
name: build_slice
description: Executes one vertical slice ticket (T# or A#) from docs/{project}_tasks.md in a single focused run — verification first, strict scope-creep capture, 2-axis fresh-context review (spec compliance + code quality), atomic commit, and auto-saved Locked Decisions. Use when the user explicitly types /build_slice <T#|A#|next> to implement a ticket from a project's Living Ticket Board. Not for ad-hoc bug audits/fixes (use /audit_code and /fix_code) or macro architecture design (use /eng_review).
argument-hint: "<T# | A# | next>"
disable-model-invocation: true
---

You are executing **Build Slice (`/build_slice`)** — one vertical ticket per focused run. Execute all passes **in order**. Change only what the selected ticket requires (`N8`).

---

## Pass 0 — Preconditions & Ticket Lock 🔒

- Verify a clean `git status --short -b` (`N1`). If dirty or not a git repository, stop and report via `[DECISION NEEDED]`.
- Read `docs/<project>_tasks.md`, `docs/<project>_handoff.md` (`Locked Decisions`, `Do not`), and the linked `spec:` plan.
- Select **one** ticket (`T#` or `A#`; if `next`, pick the first `[ ]` ticket). Mark it `[~]` in `docs/<project>_tasks.md`.
- State in 3–5 bullets before editing: exact files to touch, what will not change, and the ticket's testable *Done When* check (`10_execution.md` §1).

---

## Pass 1 — Build the Vertical Slice 🍰

- Follow `rules/70_coding.md` (Ponytail 7-step minimization ladder, plain-English naming, loud-error defaults).
- Write or update tests first when feasible (Red → Green on the expected behavior).
- **Strict Scope-Creep Capture (`N8`):** If a good new idea or adjacent issue surfaces mid-slice, **never** fold it into the active ticket. Log it immediately in `docs/<project>_tasks.md` under `Approved Mid-Build Additions (A#)` (`[ADDED · YYYY-MM-DD]`, asking *"next or end of queue?"*) or `Parked Ideas`, and finish the active slice cleanly.

---

## Pass 2 — Verify (`N4`) ✅

- Run the ticket's *Done When* checks, the full test suite, and `python scripts/validate_pass.py` (if present).
- **Web/UI slices:** Prove rendered behavior via the built-in `browser` subagent (`BROWSER_HOST_FACTS` + screenshot + zero new console errors) or `chrome-devtools-plugin` MCP — or explicitly note `Unverified` if no browser tool is available.
- **3-strike stop (`10_execution.md` §3):** If 3 targeted attempts fail, stop, report attempts + exact errors + last good commit hash, and do not try a 4th approach.

---

## Pass 3 — 2-Axis Fresh-Context Review 👀

- Spawn a fresh-context reviewer subagent. Give it **only** the ticket's *Done When* criteria, relevant `Locked Decisions`, and `git diff` — never your reasoning.
- Instruct it to review strictly on **2 axes**:
  1. **Spec Compliance:** Does the diff meet every *Done When* criterion with zero unrequested scope or broken constraints?
  2. **Code Quality:** Any bugs, Martin Fowler code smells, `rules/70_coding.md` violations, or missing edge-case tests?
- If subagents are unavailable, run the 2-axis check yourself and label it **not independent**.
- Relay any evidence-backed findings, fix real issues, and re-run Pass 2 to confirm everything stays green.

---

## Pass 4 — Update Board, Auto-Save Decisions & Commit 📌

- Mark the ticket `[x]` in `docs/<project>_tasks.md` (never invent a commit hash ahead of the commit).
- **Auto-save continuity (`30_artifacts.md` §5):** Append any new permanent `Locked Decisions` settled during this slice to `docs/<project>_handoff.md` and update `## Current State` so `Next step:` points to the next `[ ]` ticket (ensuring zero loss even if `/handoff` is skipped).
- Create **1 atomic local commit** for this slice: `feat(<ID>): <what changed>`. **Never push** — pushing is the user's call.

---

## Pass 5 — Wrap-Up & Fresh-Chat Check 🧭

- Report `Changed`, `Verified` (`command → output`), and the commit hash.
- One ticket = one focused chat: if the transcript is getting large (or the compaction guard warned), remind the user to run `/handoff` and open a fresh chat before running the next `/build_slice`.

---

## Output Rules

1. **Manual only (`disable-model-invocation: true`).** Only run when explicitly invoked via `/build_slice`.
2. **One ticket per commit (`N8`).** Never bundle two tickets or mix scope creep into the active slice.
3. **Evidence, not assertion (`N4`).** Never mark `[x]` without command + output from Pass 2.
4. **End with a one-sentence bottom line** in bold naming the completed ticket, commit hash, and next `[ ]` ticket on the board.
