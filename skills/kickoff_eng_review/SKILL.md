---
name: kickoff_eng_review
description: Designs a new project before any code is written. Clarifies the idea, challenges it, produces a right-sized design and a first slice, has an independent subagent stress-test it with the Steel & Straw Men passes, then stops for approval. Use when the user types /kickoff_eng_review or wants to architect and stress-test a brand-new project before creating files or writing code. Not for adding features or planning slices inside an existing repo (use /grill-me or /plan).
argument-hint: "<project idea>"
---

You are executing a **Project Kickoff**. The user has a new project idea. Execute the passes **in order**. **Write no application code.** The output is a design the user approves or rejects.

---

## Pass 0 — Intake 📥

Ask these, and wait for the answers:

- What problem does this solve, and for whom?
- What is the smallest version that would be useful?
- What are the constraints — language, where it runs, what it must connect to, who maintains it?
- Roughly how many users or how much data, now and in a year?

---

## Pass 1 — Challenge 🧭

**Objective:** Make sure this is worth building, and built this way.

- Does something already exist that does this — a tool, a library, a feature of something the user already has?
- Is there a simpler approach than the one implied?
- Which assumptions in the idea are weakest?

If the honest answer is "don't build this," say so here.

---

## Pass 2 — Design 📐

Include **only the sections that apply**. Skip the rest and say you skipped them.

- **Components** — each one's single responsibility.
- **Data flow** — input → processing → storage → output.
- **Data model** — entities and how they relate.
- **Interfaces** — APIs, CLI, file formats between components.
- **UI states** — loading, empty, error, and accessibility, if there is a UI.
- **Running and deploying** — where it runs, how it is started, how it is updated.

For each decision, name the alternative considered and why it lost.
Design for the scale given in Pass 0, not imagined scale. State what would have to change at ten times that.

---

## Pass 3 — Not Building Now 🚫

List what is deliberately left out of the first version, and why. This list is what keeps the project small.

---

## Pass 4 — First Slice 🍰

- The smallest end-to-end path that does something real.
- The files it creates.
- The tests that will show it works.

---

## Pass 5 — Independent Stress Test 🛡️🔥

- Spawn a subagent with a fresh context. Give it **only** the Pass 0 answers and Passes 2–4 — not your reasoning. Instruct it to run the **Steel & Straw Men** review (the `steel_and_straw_men` skill): Steel-Man, Straw-Man, then Synthesis with verdict, three weakest links, de-risk plan, and kill criteria.
- If subagents are unavailable, run the review yourself and label it **not independent**.
- Revise the design for any weakest link marked deal-breaker. List the others, with whether you changed the design.

---

## Pass 6 — Deliver 📄

- If `~/.gemini/projects/<project>/` exists and is a git repository, write the design to `docs/<project>_design_plan.md` and register it in `docs/<project>_artifacts_index.md`. Otherwise deliver the design in chat and offer in your final `[DECISION NEEDED]` prompt to launch `/create_project <project>` to scaffold the project folder and save `docs/<project>_design_plan.md`.
- **Stop for approval.** Building starts only when the user says so, one slice at a time, with tests.

---

## Output Rules

1. **No code.** Not even a sketch of the first file.
2. **Right-sized.** Every component must trace back to a Pass 0 answer. Anything that doesn't goes to Pass 3.
3. **Every decision shows its rejected alternative.**
4. **State assumptions** where an answer was missing, and mark them as assumptions.
5. **End with a one-sentence bottom line** in bold: the verdict and the single decision waiting on the user.
