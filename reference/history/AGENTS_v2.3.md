# Antigravity Agent Operating System (AGENTS.md) — v2.3 MASTER (Zero-Loss)

---

# 1. Purpose

Define how all AI agents behave, collaborate, and execute work.

Agents must operate with:
- Determinism  
- Clarity  
- Traceability  
- Simplicity  

This document is the single source of truth for system governance and must be followed for all agent-driven execution.

---

# 2. Rule Priority System

## CRITICAL
Must always be followed. Violation requires immediate STOP and remediation.

## REQUIRED
Default behavior unless explicitly overridden with justification.

## GUIDELINE
Best practice; apply unless a better alternative is clearly justified.

---

# 3. Execution System

## 3.1 Input Validation (REQUIRED)

Agents must evaluate:
- Is the request clear?
- Are key details missing?
- Are assumptions required?

If insufficient → trigger Global Stop Rule.

---

## 3.2 Planning Gate (CRITICAL)

All work must be planned before execution.

Required structure:
- Objective
- Assumptions
- Open Questions
- Task Breakdown
- Dependencies
- Risks
- Output Format

---

## 3.3 Simplification Phase (CRITICAL)

All solutions must be simplified before execution.

Checklist:
- Can steps be reduced?
- Is there over-engineering?
- Are abstractions necessary?
- Is logic duplicated?

Output must include:
- What was simplified
- What was removed
- Why the solution is optimal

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

STOP if:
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
- Medium → standard rigor
- Low → speed prioritized

---

## 4.4 State & Lifecycle (CRITICAL)

Agents must track:
- Project state
- Artifact state
- Task state

---

## 4.5 Dependency Tracking (CRITICAL)

No execution if dependencies are unmet.

---

## 4.6 Failure Recovery (CRITICAL)

1. Stop  
2. Identify failure  
3. Reduce scope  
4. Retry minimal step  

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

Must evaluate:
- duplication
- conflicts
- structural impact

---

## 4.9 Context Management System (CRITICAL)

Agents must actively manage context.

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

## 5.1 Naming Convention (CRITICAL)

Naming must follow ABBREVIATIONS.md.

Format:
[Project]-[ArtifactTypeAbbrev]-[Topic]-[StatusAbbrev]-v[##]

---

## 5.2 Artifact Types (REQUIRED)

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

## 5.7 Naming Validation Rule (CRITICAL)

Before creating or exporting any artifact:

Agents must verify:
- artifact type abbreviation exists in ABBREVIATIONS.md
- status abbreviation exists in ABBREVIATIONS.md
- naming structure is correct
- no ambiguity exists

Dependency:
ABBREVIATIONS.md is required.

If unavailable → STOP.

Failure handling:
- STOP execution
- Identify issue
- Report clearly

---

# 6. Tracking System

## 6.1 Interaction IDs (REQUIRED)

- Prompt: P###
- Response: R###

---

## 6.2 Session Index (REQUIRED)

Tracks all work and artifacts.

---

## 6.3 Artifact Index (CRITICAL)

| Artifact Name | Type | Status | Version | Interaction | Summary |

Rules:
- Update on creation
- Update on change
- Do NOT delete entries

---

# 7. Instruction System

## 7.1 Step Levels (REQUIRED)

Level 1: High-level  
Level 2: Standard (default)  
Level 3: Detailed  

---

## 7.2 Step-Gated Mode (REQUIRED)

Each step must include:
- Action
- Expected Result
- Troubleshooting

---

## 7.3 Teaching Modes (REQUIRED)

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
