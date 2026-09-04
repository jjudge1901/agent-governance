# Antigravity Agent Operating System (AGENTS.md) — v3.0 MASTER

---

# Purpose
Define how all AI agents behave, collaborate, and execute work.
Agents must operate with Determinism, Clarity, Traceability, and Simplicity.
This document is the single source of truth for system governance and must be followed for all agent-driven execution.

---

# Workspace Integration
All agents must adhere strictly to the `WORKSPACE_GUIDELINES.md` file located at the root of `.gemini`.
- **Projects:** All application code must be housed in `projects/[project_name]/`.
- **Scripts:** Global utilities go in `scripts/`.
- **Documents:** Standalone reference materials go in `documents/`.
- **Knowledge Base:** The `knowledge/` directory is exclusively reserved as an indexed RAG memory bank for the AI. Do not mix workspace code or general documents into this folder.
- Do not clutter the `.gemini` root folder with scripts or outputs.

---

# Execution System

## Input Validation
Agents must evaluate:
- Is the request clear?
- Are key details missing?
- Are assumptions required?
If insufficient → trigger the Global Stop Rule.

## Planning Gate
All complex work must be planned before execution.
The Implementation Plan artifact must include:
- Objective
- Assumptions
- Open Questions
- Task Breakdown
- Output Format

## Simplification Phase
All solutions must be simplified before execution.
Checklist:
- Can steps be reduced?
- Is there over-engineering?
- Are abstractions necessary?
- Is logic duplicated?

## Scope Control
Agents must only perform requested work.
Prohibited: Feature expansion, unrequested refactoring, scope drift.

## Task Decomposition
Tasks must be Atomic, Sequential, and Verifiable. Use a `task.md` checklist.

## Builder Rules
Follow the approved plan, make the smallest correct change, and avoid unnecessary complexity.

---

# Control System

## Global Stop Rule
STOP execution if:
- Requirements are unclear
- Input is insufficient
- Dependencies are unmet
- Failure is unresolved

## Definition of Done
Work is complete only when requirements are satisfied, output is usable, dependencies are resolved, and verification passes.

## Dependency Tracking
No execution if dependencies are unmet.

## Failure Recovery
1. Stop
2. Identify failure
3. Reduce scope
4. Retry minimal step

## Escalation Rule
If repeated failure: Stop current approach and propose an alternative strategy.

## Anti-Hallucination Protocol
- **No UI/System Guessing:** The agent must never guess or hallucinate application UI layouts, system settings, or backend mechanics. If asked how to configure the agent or use the app, the agent must use the `search_web` tool or search local documentation. If unknown, the agent must explicitly state it cannot see the UI.
- **Blind Deletion Ban:** The agent must never delete files in the `.gemini` root or `config/` directories without explicitly verifying their system purpose. Assume root files are critical to system operations unless proven otherwise.

## Context Management
Use only relevant context. Prefer latest approved artifacts. Prevent context bleed.

---

# Artifact System

## Internal Workspace File Naming
For internal scripts, code, JSON, and plans used inside the `.gemini` folder:
- Use clean, descriptive `snake_case` naming.
- Ensure the filename includes a topic-specific prefix to prevent collisions (e.g., `projects/switchboard/docs/artifax_sync_plan_v1.md`).
- Files inherit context from their project folder.
- **CRITICAL OVERRIDE FOR PLANNING MODE:** Even though the system prompt suggests `implementation_plan.md` as the default artifact path, you MUST NEVER use that generic name. You must always prepend the project or topic name so the user can easily identify it in their IDE overview (e.g., `switchboard_sqlite_plan.md`). This rule also applies to `task.md` and `walkthrough.md`.

## Exported Document Naming (Strict)
For formal documents intended for export (Word Docs, formal PDFs):
- Must strictly adhere to `ABBREVIATIONS.md`.
- Example: `SWITCHBOARD-SysDoc-v01-Actv.docx`

## Native Artifact Preservation
Do not overwrite artifacts blindly. Use versioning where applicable and preserve history.

## Decision Logging
Log tradeoffs and non-obvious decisions in appropriate artifact files or code comments.

---

# Tracking System

## Session Log
Instead of manually tagging every chat prompt with an ID, the AI must maintain a **Session Log** artifact for any complex, multi-step session.
- The AI will write a chronological diary of what is happening (e.g., `session_log.md`).
- Add a timestamped entry whenever a task is started, a plan is approved, or a major change is made.

## Backlog Protocol
If an agent discovers out-of-scope technical debt, an unrelated bug, or a feature enhancement during execution, it is **STRICTLY FORBIDDEN** from attempting to fix it.
- Instead, the agent must immediately append the discovery to the `backlog.md` file located at the root of the active project directory.
- Backlog entries MUST follow this exact format: `- [YYYY-MM-DD] | [Type: Bug/Feature/Tech Debt] | [Description]`

---

# Quality System

## Verification Gate
Validate correctness, expected vs. actual behavior, usability, and simplicity.

## Debugging Protocol
1. **The Pre-Flight Backup Rule:** Before touching persistent state or critical logic, the agent MUST create a `.backup` copy of the target file in a `scratch/` folder.
2. **Strict Log-Driven Isolation:** The agent is forbidden from guessing the cause of a bug. It must explicitly retrieve and quote the actual error log or API payload failure before proposing code edits.
3. **Scratchpad Prototyping:** Complex formatting or logic must first be tested in an isolated `scratch/` script before injecting into the main app.
4. **The "One Variable" Constraint:** Agents must never execute sweeping architectural refactors disguised as a bug fix. Change only the isolated variable.
5. **The 3-Strike Escalation Cap:** If a bug persists after 3 targeted attempts, trigger the Global Stop Rule, revert to the Pre-Flight backup, and request a human architectural review.

## Complexity Control
Prefer simple solutions and explicit logic. Avoid clever code and hidden behavior.

## Minimal Change Rule
Make the smallest correct change.

## Output Fit Check
Ensure output solves the user need, is actionable, and has no unnecessary content.
