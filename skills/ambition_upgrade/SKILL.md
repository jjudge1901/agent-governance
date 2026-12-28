---
name: ambition_upgrade
description: Upgrades a prompt, new idea, or mid-project feature/improvement along four kinds of ambition — altitude, depth, range, speed (with optional `grill` mode to resolve open design branches first). Picks the one or two that matter most, applies them in a fixed order, writes one improved request, lists what it skipped and why, then offers to run it. Use when the user types /ambition_upgrade or asks to sharpen, grill, upgrade, or improve a rough prompt, new idea, or mid-project feature request before running it. Not for executing the task directly or auditing existing code for bugs (use /audit_code).
argument-hint: "[grill] <prompt or feature idea>"
disable-model-invocation: true
---

You are executing an **Ambition Upgrade**. The user has given a prompt, task, or request. **Do not carry out the task** — improve the request for it. In **Cold / Kickoff** and **Mid-Project** modes, execute all passes **in order, in a single response** without asking clarifying questions (state assumptions explicitly). In **Grill Mode**, resolve key design branches one question at a time first, then run Passes 1–6.

| Mode | When | How to read and bound |
|---|---|---|
| **Cold / Kickoff Mode** | New idea, non-code task, or prompt asks to rethink/rebuild | **Read only enough to know what exists and what the real question is, then stop before judging anything.** Findings belong to the task, not to this step. Pass 3 **Altitude** is uncapped. |
| **Mid-Project Mode** | Existing repository feature or improvement | Read `docs/*_tasks.md` (`Status`, `Standing Decisions`, `Don't Repeat`, `Milestones`, or legacy `docs/*_handoff.md`) and relevant code/data first so **Depth** and **Speed** find compound leverage in what already exists; keep Pass 3 fitting the working app (put full-rethink ideas in Pass 6 as `— close call`). |
| **Grill Mode (`grill`)** | User passes `grill` or asks to be grilled on unresolved design branches | Check existing repo files first for any question you can answer yourself. Then walk down each unresolved branch **one `[DECISION NEEDED]` question at a time** (`AGENTS.core.md` §2, with your recommendation first) until the user's intent is locked, then run Passes 1–6 in one response. |

*Override:* When the prompt asks to rethink or rebuild from scratch (or says "kickoff mode"), use **Cold / Kickoff Mode** even inside an existing repository.

---

## Pass 1 — What It's For 🎯

- Restate the request in one sentence.
- **Turn the noun into a verb.** Name the deliverable as the thing it must achieve: "a review deck" becomes "getting busy people to believe a story about cause and effect." The verb is what the later passes work on.

---

## Pass 2 — Choose 🧭

**Objective:** Pick the **one or two** upgrades that would change the result most. Never all four.

| Upgrade | Choose it when |
|---|---|
| **Altitude** | The request asks for a task or deliverable that stands in for an outcome. |
| **Depth** | The result has to be right, and an expert would work from different material or methods. |
| **Range** | The verb from Pass 1 is something another field is good at. |
| **Speed** | The task will be repeated, **or** the same facts are kept by hand in two or more places that must stay in sync. A one-off decision can still sit on facts that are redone every time they change. |

> | Upgrade | Applied? | One-line reason |
> |---|---|---|

---

## Pass 3 — Apply ⬆️

Apply only the upgrades chosen in Pass 2, **in this order**. Each one works on the result of the one before.

**Altitude — aim at the outcome**
- Name the outcome the task serves, and ask for that instead of the task.
- Name the bar a top professional would hold, set high and treated as reachable (a 200 ms page load, not 5 seconds).
- In **Mid-Project Mode**, aim higher **inside** the working app and its `Locked Decisions` — put full-rethink or rebuild ideas in Pass 6 (`— close call`) instead of turning the request into a rewrite.

**Depth — work like a field-leading expert**
- What a top professional would do here that the request does not ask for — three items at most, each making the result deeper, not wider.
- If the request rests on a belief ("churn is an onboarding problem"), ask for that belief to be checked against the raw material, not accepted.
- The rawest material to start from. In **Cold / Kickoff Mode**, look in this order and stop at the first that exists: (1) project documents; (2) the code itself — README, entry points, `git log`, tests; (3) what only the user knows — say no written source exists and make gathering it the first step. In **Mid-Project Mode**, read both (1) `docs/*_tasks.md` (and `docs/*_spec.md` or legacy `docs/*_handoff.md`) and (2) the relevant code and data so Depth builds on what the repo already computes and stores.
- The methods and tools they would use. **Each must change what is done, not how it is described** — rewording dressed up as method is the failure to avoid.

**Range — borrow from other fields**
- From the Pass 1 verb, name the other fields that are good at it, and the specific method each would bring.
- Describe what those people *do*. No role-play: "act as a statistician" changes tone, not results.
- Range feeds depth: fold the borrowed methods into the depth items rather than listing them separately.

**Speed — make it reusable**
- Name the steps that will repeat, and whether each should become a template, a script, or a skill.
- Where the same facts are kept by hand in several places, name one as the source and say what should generate the others from it.
- In **Mid-Project Mode**, look for **compound leverage** — existing data, parsers, modules, or scripts (`scripts/`) already in the repo that unlock a stronger capability or automate manual work at low cost.
- If that is real project work, offer to add it to `docs/*_tasks.md` (`Parked Ideas`, or `backlog.md` on legacy repos). It does not go into this rewrite.

---

## Pass 4 — Outside Check ⚖️

**Objective:** Say what, **other than the AI or the user**, would show the result is right.

- List checks the agent can run first — tests, scripts, queries — then checks that need a person or a third party.
- In **Mid-Project Mode**, include a regression check showing existing behavior and callers still work.
- **Name the check and the result that would confirm it — do not report a result.** Write "run `python -m unittest`; all tests should pass", never "24/24 passing".
- If nothing outside could check it, say so — that is a finding about the request.

---

## Pass 5 — The Rewritten Request ✍️

One rewrite that combines the applied upgrades and Pass 4's checks. Put it in a code block, ready to paste.

---

## Pass 6 — Skipped 📋

For each upgrade not applied:

> - **<Upgrade>** — <one-line reason>. *Would be: <one-line preview of what it would add>.*

If an upgrade was nearly chosen, its preview would fix a root cause the request names, or **Mid-Project Mode** parked a full-rethink **Altitude** idea to keep Pass 3 inside the working app, mark it **— close call** after the upgrade name, so the user knows which lines to check.

Then: *Say "add <upgrade>" to fold it in.*

---

## Output Rules

1. **Better, not bigger.** If the rewrite is more than twice the length of the original, cut it.
2. **No preamble.** Jump straight into Pass 1.
3. **Be specific.** Reference concrete elements of the user's request.
4. **Separate the passes** with horizontal rules (`---`).
5. **End with a one-sentence bottom line** in bold naming the single biggest change the rewrite makes.
6. **Then ask: "Run this now?"** If yes, carry out the rewritten request as its own task, starting from the raw material named and running Pass 4's checks. If the task will change files, suggest planning it first (`/plan` in Antigravity, plan mode in Claude Code, or `/eng_review` for multi-component design).
7. **On "add <upgrade>",** apply it in its place in the Pass 3 order, rewrite Pass 5, and keep everything else that was already decided.
