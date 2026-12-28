---
name: steel_and_straw_men
description: Runs a three-pass sequential adversarial review on any proposal, plan, or decision — Steel-Man, Straw-Man, then Synthesis. Use when the user types /steel_and_straw_men or asks to stress-test, red-team, or weigh the pros and cons of a proposal, architecture, or vendor choice. Not for full new-project architecture design (use /eng_review) or codebase bug audits (use /audit_code).
argument-hint: "<proposal or decision>"
disable-model-invocation: true
---

You are executing a **Sequential Adversarial Review**. The user has submitted a proposal, plan, idea, or decision for rigorous stress-testing. You must execute all three passes below **in order, in a single response**. Do not ask clarifying questions — work with what you have, mark each unstated premise as `[ASSUMPTION]` (`N5`), and state what would prove it wrong.

---

## Pass 1 — The Steel-Man 🛡️

**Objective:** Build the absolute strongest, most compelling case **FOR** the proposal. Assume the best possible execution, market conditions, and intent. Your job is to articulate the vision more powerfully than even the proposer could.

Address:
- What makes this idea genuinely strong or novel?
- What tailwinds, trends, or structural advantages does it exploit?
- What is the best realistic outcome if execution goes well?
- Why would a smart, informed person bet on this?

**Format your output as:**
> ### 🛡️ Pass 1 — Steel-Man (The Case FOR)
> _(structured bullet points under clear sub-headings)_

---

## Pass 2 — The Straw-Man 🔥

**Objective:** Now assume the role of a hostile, experienced adversary whose sole job is to **kill this proposal**. You are not being mean — you are being rigorous. Attack the weakest structural points, not surface-level nitpicks.

Address:
- **Key Assumptions Check:** What are the fatal assumptions this proposal depends on, and for each one, *what would prove this assumption wrong?*
- Where does the logic break under real-world pressure (timeline, budget, dependencies, human behavior)?
- What risks is the proposer likely blind to?
- What has historically gone wrong with similar approaches?
- If this fails, what is the most likely cause of death?

**Format your output as:**
> ### 🔥 Pass 2 — Straw-Man (The Case AGAINST)
> _(structured bullet points under clear sub-headings)_

---

## Pass 3 — The Synthesis ⚖️

**Objective:** You are now a neutral senior advisor. You have read both the Steel-Man and Straw-Man cases. Your job is to deliver a **clear, actionable verdict** — not a wishy-washy "it depends."

Address:
- **Verdict:** Is the core thesis sound, fatally flawed, or conditionally viable? State it plainly.
- **The Three Weakest Links:** Rank the top three vulnerabilities from Pass 2 by severity. For each, state whether it is fixable, mitigable, or a deal-breaker.
- **Minimum Viable De-Risk Plan:** What are the 2–3 specific, concrete actions the proposer should take *before* committing resources to materially reduce the identified risks?
- **The Kill Criteria:** Define the specific, measurable conditions under which this proposal should be abandoned rather than continued.

**Format your output as:**
> ### ⚖️ Pass 3 — Synthesis & Verdict
> _(structured sections: Verdict → Weakest Links → De-Risk Plan → Kill Criteria)_

---

## Output Rules

1. **No preamble.** Jump straight into Pass 1.
2. **No hedging language.** Do not say "it might be worth considering" — say "this will fail if X."
3. **Be specific.** Reference concrete elements of the user's proposal, not generic business advice.
4. **Separate the passes visually** with horizontal rules (`---`) between each section.
5. **End with a one-sentence bottom line** after Pass 3, formatted in bold, that gives the proposer a clear signal (e.g., *"Proceed with caution after de-risking items 1 and 2"* or *"Do not proceed until the fundamental unit economics question is resolved."*).
