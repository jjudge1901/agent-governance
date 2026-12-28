---
name: eng_review
description: Designs a new project or a mid-project feature/architectural upgrade before any code is written. Clarifies context, challenges the approach, produces a right-sized design and first slice, has an independent subagent stress-test it with the Steel & Straw Men passes, then stops for approval. Use when the user types /eng_review or wants to architect and stress-test a brand-new project or a multi-component upgrade in an existing repository before writing code. Not for sharpening a rough prompt first (use /ambition_upgrade) or auditing existing bugs (use /audit_code).
argument-hint: "<project or feature idea>"
disable-model-invocation: true
---

You are executing an **Engineering Review (`/eng_review`)**. Execute the passes **in order**. **Write no application code.** The output is a design the user approves or rejects.

| Mode | When | Scope |
|---|---|---|
| **New Project Mode** | Brand-new project idea (`0 → 1`) with no existing codebase | Clarify greenfield problem, constraints, and scale; design components and first slice from scratch; deliver `docs/<prefix>_spec.md` (or offer `/create_project <project>`). |
| **Mid-Project Mode** | Feature upgrade or architectural improvement in an existing repository (`1 → 2`) | Check `git status --short -b` first (`N1`), read project continuity and touched entry points before asking questions, protect existing behavior and `Locked Decisions`, and deliver `docs/<prefix>_<topic>_plan.md`. |

---

## Pass 0 — Intake 📥

- **New Project Mode —** ask these, and wait for the answers:
  - What problem does this solve, and for whom?
  - What is the smallest version that would be useful?
  - What are the constraints — language, where it runs, what it must connect to, who maintains it?
  - Roughly how many users or how much data, now and in a year?
- **Mid-Project Mode —** verify clean `git status --short -b` (`N1`; stop if dirty or not a git repository), then read `docs/<prefix>_tasks.md` (`Status`, `Standing Decisions`, `Don't Repeat`, `Milestones`, or legacy `docs/<prefix>_handoff.md`), `docs/<prefix>_spec.md`, and the touched entry points/modules first. Ask only what the repo does not answer — including what outcome this upgrade serves, the smallest useful version, and **what existing behavior, callers, or data must not break** — and wait.
- **Facts vs. Decisions:** Before moving to Pass 2, separate verified **Facts** (code, data, constraints, user answers) from open **Decisions** (choices the user must make). Never treat an open decision as a settled fact; resolve open decisions one at a time (`AGENTS.core.md` §2) before locking the design.

---

## Pass 1 — Challenge 🧭

**Objective:** Make sure this is worth building, and built this way.

- Apply `rules/70_coding.md` (Ponytail 7-step minimization ladder, plain-English naming, loud-error defaults) before proposing new components, wrappers, or external dependencies.
- Does something already exist that does this — a tool, a library, a feature of something the user already has?
- In **Mid-Project Mode**, does this conflict with `Standing Decisions` or `Do not` in `docs/<prefix>_tasks.md` (or legacy `docs/<prefix>_handoff.md`), overlap an active Milestone or Parked Idea, or belong as an extension/flag on an existing script (`scripts/`) or module instead of a new component?
- Is there a simpler approach than the one implied?
- **Key Assumptions Check:** Which assumptions in the idea are weakest, and for each one, *what would prove this assumption wrong?*

If the honest answer is "don't build this," say so here.

---

## Pass 2 — Design 📐

Include **only the sections that apply**. Skip the rest and say you skipped them.

- **Components** — each one's single responsibility.
- **Data flow** — input → processing → storage → output.
- **Data model** — entities and how they relate.
- **Interfaces** — APIs, CLI, file formats between components.
- **UI states** — loading, empty, error, and accessibility (plus `docs/mockups/<project>_<topic>_mockup.<html|svg|png>` when a companion visual mockup applies), if there is a UI.
- **Running and deploying** — where it runs, how it is started, how it is updated.
- **Prototype-before-Spec** — if the design hinges on an unproven UI interaction, unfamiliar API, or risky integration, specify a tiny throwaway spike in `scratch/` (or a `docs/mockups/<project>_<topic>_mockup.html` visual mockup) to prove that risk **before** locking a multi-slice spec.
- **What will not change** *(Mid-Project Mode)* — callers, interfaces, data files, and working behaviors explicitly held constant (`10_execution.md` §1).
- **Backwards compatibility** *(Mid-Project Mode)* — impact on existing state, config, or data formats, migration path, and how the change rolls back cleanly.

For each decision, name the alternative considered and why it lost.
Design for the scale given in Pass 0, not imagined scale. State what would have to change at ten times that.

---

## Pass 3 — Not Building Now 🚫

List what is deliberately left out of this version, and why (in **Mid-Project Mode**, park adjacent cleanup or out-of-scope findings in `docs/<project>_tasks.md` (`Parked Ideas`, or legacy `backlog.md`) per `N8`). This list is what keeps the work small.

---

## Pass 4 — First Slice 🍰

- The smallest end-to-end path that does something real.
- The files it creates (or touches, in **Mid-Project Mode**).
- The tests that will show it works — plus, in **Mid-Project Mode**, the existing regression tests or checks that must stay green.

---

## Pass 5 — Independent Stress Test 🛡️🔥

- Spawn a subagent with a fresh context. Give it **only** the Pass 0 context/answers (plus relevant `Locked Decisions` in **Mid-Project Mode**) and Passes 2–4 — not your reasoning. Instruct it to run the **Steel & Straw Men** review (the `steel_and_straw_men` skill): Steel-Man, Straw-Man, then Synthesis with verdict, three weakest links, de-risk plan, and kill criteria.
- If subagents are unavailable, run the review yourself and label it **not independent**.
- Revise the design for any weakest link marked deal-breaker. List the others, with whether you changed the design.

---

## Pass 6 — Deliver 📄

- **New Project Mode:** If `~/.gemini/projects/<project>/` exists and is a git repository, write the specification to `docs/<prefix>_spec.md` (`type: spec`, normalized lowercase alphanumeric `<prefix>`, YAML header + `## Sources` + milestone `## Changelog`, `30_artifacts.md` §2–§3). Otherwise deliver the design in chat and offer in your final `[DECISION NEEDED]` prompt to launch `/create_project <project>` to scaffold the project folder and save `docs/<prefix>_spec.md`.
- **Mid-Project Mode:** Write the plan to `docs/<prefix>_<topic>_plan.md` (`type: plan`, YAML header + milestone `## Changelog`, `30_artifacts.md` §2–§3). Update `docs/<prefix>_artifacts_index.md` only if the project maintains one.
- **Ticket Board (`docs/<prefix>_tasks.md`):** Include a proposed slice breakdown (`T1..Tn`) with testable *Done When* checks. In **Mid-Project Mode**, include a final cleanup ticket (`Tn: Fold shipped changes from docs/<prefix>_<topic>_plan.md into docs/<prefix>_spec.md and git mv the plan into docs/archive/ with status: superseded`). Once the user approves the design, write or append those tickets into `docs/<prefix>_tasks.md` (`30_artifacts.md` §5) so execution runs one slice per commit.
- **Stop for approval.** Building starts only when the user says so, one slice at a time, with tests.

---

## Output Rules

1. **No code.** Not even a sketch of the first file.
2. **Right-sized.** Every component must trace back to a Pass 0 answer. Anything that doesn't goes to Pass 3.
3. **Every decision shows its rejected alternative.**
4. **State assumptions** where an answer was missing: mark each as `[ASSUMPTION]` (`10_execution.md` §1 / `N5`) and pair it with one line answering *"What would prove this assumption wrong?"*
5. **End with a one-sentence bottom line** in bold: the verdict and the single decision waiting on the user.
