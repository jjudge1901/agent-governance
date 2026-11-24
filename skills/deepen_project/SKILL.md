---
name: deepen_project
description: Makes a prompt or task deeper, not bigger. Names what a top professional would do that wasn't asked for, the rawest material they would start from, the methods and tools they would use, and what outside evidence would show the result is right — then rewrites the request to ask for exactly that. Use when the user types /deepen_project or asks for a depth-only rewrite of a prompt without changing its altitude, range, or speed. Not for multi-axis prompt upgrades (use /ambition_upgrade) or executing the task directly.
argument-hint: "<prompt or task>"
---

You are executing a **Prompt Deepening**. The user has given a prompt, task, or request. Execute all passes **in order, in a single response**. **Do not carry out the task** — improve the request for it. Do not ask clarifying questions; state assumptions explicitly.

**Read only enough to know what exists and what the real question is, then stop before judging anything.** Findings belong to the task, not to this step — analysis done against the original request is either thrown away or anchors the real work.

---

## Pass 1 — What It's For 🎯

- Restate the request in one sentence.
- Name what the user is actually trying to achieve, which may differ from what they asked for.

---

## Pass 2 — The Professional Gap 🧠

**Objective:** Name what a top professional in this field would do here that the request does not ask for.

- Be specific to this request, not generic best practice.
- Three items at most. Each must make the result **deeper**, not wider.

---

## Pass 3 — Raw Material 🧱

- Name the rawest source a professional would start from — the code, the data, the logs, the primary document — instead of a summary, a memory, or something already digested.
- Say where that material is, if known.
- Look in this order, and stop at the first that exists:
  1. Project documents — plans, specs, handoffs, backlog.
  2. The code itself — README, entry points, `git log`, tests.
  3. What only the user knows. Say no written source exists, and make gathering it the first step of the rewritten request.

---

## Pass 4 — Methods and Tools 🛠️

- Name the specific methods and tools a professional would use: named techniques, commands, libraries, instruments.
- No generic advice ("be thorough", "follow best practices").

---

## Pass 5 — Outside Check ⚖️

**Objective:** Say what, **other than the AI or the user**, would show the result is right.

- A test that passes, a measurement, a source document that agrees, a third party, a reproducible command.
- **Name the check and the result that would confirm it — do not report a result.** Write "run `python -m unittest`; all tests should pass", never "24/24 passing". Checks are run when the task runs, where their output can be seen.
- If nothing outside could check it, say so — that is a finding about the request.

---

## Pass 6 — The Rewritten Request ✍️

Rewrite the original request so it asks for exactly what Passes 2–5 found. Put it in a code block, ready to paste.

---

## Output Rules

1. **Deeper, not bigger.** The rewrite adds depth and an outside check, not scope. If it is more than twice the length of the original, cut it.
2. **No preamble.** Jump straight into Pass 1.
3. **Be specific.** Reference concrete elements of the user's request.
4. **Separate the passes** with horizontal rules (`---`).
5. **End with a one-sentence bottom line** in bold naming the single biggest change the rewrite makes.
6. **Then ask: "Run this now?"** If the user says yes, carry out the rewritten request as its own task, starting from Pass 3's sources and running Pass 5's checks.
