# ABBREVIATIONS.md — Master Abbreviation Standard

---

## 1. Purpose

Define all approved abbreviations used across the Antigravity system.

This document is the single source of truth for artifact naming conventions and must be referenced by:

- `AGENTS.md` — the generated contract at the repo root
- `reference/export_to_word.md` — was `EXPORT_TO_WORD.md`
- All artifact generation processes

`WORKFLOWS.md` and `TEMPLATES.md` were listed here and **have never existed in this
repo** — checked 2026-10-06. Removed rather than left as pointers to nothing.

---

## 2. Core Rule (CRITICAL)

**For Exported Documents (Formal Word Docs, PDFs):**
All file names must use abbreviations defined in this document.
Other documents must:
- reference this file  
- not redefine abbreviations locally  
- not introduce unapproved abbreviations  

**For Internal Workspace Files (Python scripts, internal JSON/Markdown):**
- You are EXEMPT from strict abbreviation rules.
- Instead, use descriptive `snake_case` names and place the file in its correct `projects/` folder context.

---

## 3. Naming Structure (REQUIRED)

[Project]-[ArtifactTypeAbbrev]-[Topic]-[StatusAbbrev]-v[##]

---

## 4. Artifact Type Abbreviations

| Full Name | Abbreviation | Notes |
|----------|-------------|------|
| ImplementationPlan | ImpPlan | Core planning artifact |
| TaskList | TaskList | Already concise |
| DecisionLog | DecLog | Tracks decisions |
| ValidationReport | ValRpt | Output validation |
| ChangeSummary | ChgSum | Change tracking |
| RiskRegister | RiskReg | Risk tracking |
| RequirementsSummary | ReqSum | Requirements overview |
| DebugReport | DbgRpt | Debugging results |
| SessionIndex | SessIdx | Master tracking artifact |
| WordExport | WrdExp | Exported document |
| SystemDocumentation | SysDoc | System-level guides and docs |

---

## 5. Status Abbreviations

| Full | Abbreviation | Notes |
|------|-------------|------|
| Draft | Drft | Work in progress |
| Active | Actv | Current working version |
| Review | Revw | Under review |
| Approved | Appr | Finalized |
| Superseded | Supr | Replaced |
| Archived | Arch | Retired |

---

## 6. Topic Abbreviation Rules

Use readable shortening:

| Full Topic | Abbreviation |
|-----------|-------------|
| Artifact Naming | ArtfName |
| Export Workflow | ExpFlow |
| User Authentication | UserAuth |
| Data Processing | DataProc |
| Integration Testing | IntTest |

Rules:
- Maintain readability  
- Avoid excessive shortening  
- Avoid ambiguous acronyms  
- Use Title Case  

---

## 7. General Rules (CRITICAL)

Abbreviations must be:
- readable  
- consistent  
- unique  
- predictable  
- reversible  

---

## 8. Formatting Rules

- Use Title Case  
- Do not use ALL CAPS  
- Do not mix styles  

---

## 9. Examples

Full (NOT allowed):
ORG-WordExport-ImplementationPlan-Active-v01.docx  

Correct:
ORG-ImpPlan-ArtfName-Actv-v01.docx  

---

## 10. Enforcement Rules (CRITICAL)

Systems must:
- validate naming  
- reject invalid abbreviations  
- enforce consistency  

---

## 11. Validation Requirements

Before artifact creation:
- abbreviation must exist  
- naming must be correct  
- ambiguity must not exist  

If invalid → STOP

---

## 12. Dependency Rule

This file is required for:
- artifact creation  
- export workflows  
- naming validation  

If missing → STOP

---

## 13. Change Management (CRITICAL)

All updates must follow Document Change Protocol.

Must include:
- change description  
- justification  
- conflict check  
- impact  

---

## 14. Anti-Patterns (PROHIBITED)

- full names in file names  
- ad-hoc abbreviations  
- unclear acronyms  
- duplication across files  

---

## 15. System Integration

Referenced by:
- `AGENTS.md`
- `reference/export_to_word.md`

---

## 16. Design Principle

Abbreviations must reduce friction without reducing clarity.

---
