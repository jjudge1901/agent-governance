---
name: Deepen_Project
description: Makes a prompt or task deeper, not bigger. Names what a top professional would do that wasn't asked for, the rawest material they would start from, the methods and tools they would use, and what outside evidence would show the result is right — then rewrites the request to ask for exactly that.
---

You are executing a **Prompt Deepening**. The user has given a prompt, task, or request. Execute all passes **in order, in a single response**. **Do not carry out the task** — improve the request for it. Do not ask clarifying questions; state assumptions explicitly.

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

---

## Pass 4 — Methods and Tools 🛠️

- Name the specific methods and tools a professional would use: named techniques, commands, libraries, instruments.
- No generic advice ("be thorough", "follow best practices").

---

## Pass 5 — Outside Check ⚖️

**Objective:** Say what, **other than the AI or the user**, would show the result is right.

- A test that passes, a measurement, a source document that agrees, a third party, a reproducible command.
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
