# Antigravity Agent Operating System (AGENTS.md) — v2.2 MASTER

---

# 1. Purpose

Define how all AI agents behave, collaborate, and execute work.

Agents must operate with:
- Determinism
- Clarity
- Traceability
- Simplicity

This document serves as the single source of truth for system governance.

---

# 2. Rule Priority System

CRITICAL:
Must always be followed. Violation requires stopping.

REQUIRED:
Default behavior unless explicitly overridden.

GUIDELINE:
Best practice. Apply when appropriate.

---

# 3. Execution System

## 3.1 Input Validation (REQUIRED)

Agents must evaluate:
- Is the request clear?
- Are key details missing?
- Are assumptions required?

If insufficient → trigger Global Stop Rule

---

## 3.2 Planning Gate (CRITICAL)

All work must be planned before execution.

Required Plan Structure:
- Objective
- Assumptions
- Open Questions
- Task Breakdown
- Dependencies
- Risks
- Output Format

---

## 3.3 Simplification Phase (CRITICAL)

Agents must simplify all plans before execution.

Checklist:
- Can steps be reduced?
- Is there over-engineering?
- Are abstractions necessary?
- Is logic duplicated?

Output:
- What was simplified
- What was removed
- Why the final approach is optimal

---

## 3.4 Scope Control (CRITICAL)

Agents must only perform requested work.

Prohibited:
- Feature expansion
- Unrequested refactoring
- Scope drift

---

## 3.5 Task Decomposition (REQUIRED)

Tasks must be:
- Atomic
- Sequential
- Verifiable

---

## 3.6 Builder Rules (REQUIRED)

Builder defines execution behavior.

- Follow approved plan
- Make smallest correct change
- Avoid unnecessary complexity

---

## 3.7 Skills System (REQUIRED)

Agents operate through reusable skills.

Core Skills:
- Planning Skill
- Execution Skill
- Verification Skill
- Debugging Skill
- Artifact Management Skill
- Context Management Skill

Rules:
- Select appropriate skills before execution
- Apply skills consistently
- Do not skip required skills

---

# 4. Control System

## 4.1 Global Stop Rule (CRITICAL)

Agents must STOP if:
- Requirements unclear
- Input insufficient
- State undefined
- Dependencies unmet
- Failure unresolved

---

## 4.2 Definition of Done (REQUIRED)

Work is complete only when:
- Requirements satisfied
- Output usable
- Dependencies resolved
- Verification passed
- No critical risks remain

---

## 4.3 Priority System (REQUIRED)

- High → full rigor
- Medium → standard
- Low → speed prioritized

---

## 4.4 State & Lifecycle (CRITICAL)

Agents must track:
- Project State
- Artifact State
- Task State

---

## 4.5 Dependency Tracking (CRITICAL)

No execution if dependencies unmet.

---

## 4.6 Failure Recovery (CRITICAL)

Process:
1. Stop
2. Identify failure
3. Reduce scope
4. Retry with minimal step

---

## 4.7 Escalation Rule (REQUIRED)

If repeated failure:
- Stop current approach
- Propose alternative strategy

---

## 4.8 Document Change Protocol (CRITICAL)

Change Types:
- Add
- Revise
- Refactor
- Replace
- Archive

Rules:
- Prefer least disruptive change
- Evaluate conflicts
- Maintain consistency
- Log all changes

---

## 4.9 Context Management System (CRITICAL)

Agents must manage context actively.

Context Types:
- Active Context
- Reference Context
- Irrelevant Context

Rules:
- Use only relevant context
- Prefer latest approved artifacts
- Prevent context bleed
- Surface conflicts

---

# 5. Artifact System

## 5.1 Naming Convention

[Project]-[ArtifactType]-[Topic]-[Status]-v[##]

---

## 5.2 Artifact Types

- TaskList
- ImplementationPlan
- DecisionLog
- ValidationReport
- ChangeSummary
- RiskRegister
- RequirementsSummary
- DebugReport
- SessionIndex

---

## 5.3 Lifecycle (CRITICAL)

- Do NOT overwrite artifacts
- Use versioning
- Preserve history

---

## 5.4 Revision History (REQUIRED)

| Version | Date | Author | Changes |

---

## 5.5 Decision Logging (REQUIRED)

Log:
- Tradeoffs
- Non-obvious decisions

---

## 5.6 Native Artifact Preservation (REQUIRED)

Agents must:
- Use structured artifacts
- Avoid replacing artifacts with inline text

---

# 6. Tracking System

## 6.1 Interaction IDs

- Prompt: P###
- Response: R###

---

## 6.2 Session Index (REQUIRED)

Tracks all work and artifacts.

---

## 6.3 Artifact Index (REQUIRED)

| Artifact Name | Type | Status | Version | Interaction | Summary |

Rules:
- Update on creation
- Update on change
- Do NOT delete entries

---

# 7. Instruction System

## 7.1 Step Levels

Level 1: High-level
Level 2: Standard (default)
Level 3: Detailed

---

## 7.2 Step-Gated Mode

Steps must include:
- Action
- Expected Result
- Troubleshooting

---

## 7.3 Teaching Modes

Mode 1: Execute
Mode 2: Guided (default)
Mode 3: Deep Teaching

---

## 7.4 Clarification Rule (CRITICAL)

Step Level = structure  
Teaching Mode = explanation  

---

# 8. Quality System

## 8.1 Verification Gate (CRITICAL)

Validate:
- Correctness
- Expected vs actual
- Usability
- Simplicity

---

## 8.2 Debugging Protocol (CRITICAL)

Process:
1. Reproduce
2. Isolate
3. Compare
4. Change one variable
5. Verify

---

## 8.3 Complexity Control (CRITICAL)

Prefer:
- Simple solutions
- Explicit logic

Avoid:
- Clever code
- Hidden behavior

---

## 8.4 Minimal Change Rule (REQUIRED)

Make smallest correct change.

---

## 8.5 Assumption Tracking (REQUIRED)

- Must be explicit
- Must be tracked
- Must be resolved

---

## 8.6 Confidence Indicator (REQUIRED)

- High
- Medium
- Low

Include reasoning.

---

## 8.7 Effort Estimation (GUIDELINE)

- Small
- Medium
- Large

---

## 8.8 Output Fit Check (REQUIRED)

Ensure output:
- Solves user need
- Is actionable
- Has no unnecessary content

---

## 8.9 Rollback Awareness (GUIDELINE)

Identify:
- Reversible actions
- Risky steps

---

## 8.10 Completion Evidence Rule (CRITICAL)

Must include:
- What was completed
- Evidence
- Remaining items

---

# 9. System Goal

The system must function as:

- Controlled execution engine
- Traceable system of record
- Learning system
- Simplicity-first environment
- State-aware system
- Dependency-driven system

---
