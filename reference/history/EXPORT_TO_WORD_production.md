# EXPORT_TO_WORD.md — Production Specification

---

## 1. Purpose

Define the governed process for exporting Antigravity artifacts into completed `.docx` files.

This specification ensures exports are:

- consistent
- traceable
- Word-compatible
- aligned with AGENTS.md

---

## 2. Supported Source Artifacts

- ImplementationPlan
- TaskList
- DecisionLog
- ValidationReport
- ChangeSummary

---

## 3. Export Target

Generate a new `.docx` artifact.

Export must:

- not require manual copy/paste
- not modify the source artifact
- produce a complete Word document that opens natively in Microsoft 365 without Compatibility Mode

---

## 4. Core Rule (CRITICAL)

Export is a transformation, not a rewrite.

Agents must:

- preserve meaning
- preserve structure unless required for Word formatting
- not remove required content

---

## 5. Execution Alignment

Export must follow:

Execution System → Control System → Skills System → Artifact System → Tracking System → Quality System

---

## 6. Skill Invocation (REQUIRED)

The following skills must be applied:

1. Context Management Skill
2. Artifact Management Skill
3. Execution Skill
4. Verification Skill

Agents must not skip required skills.

---

## 7. Pre-Export Validation (CRITICAL)

Before export, agents must validate:

### 7.1 Artifact State
- Must be Active or Approved
- Must not be Superseded or Archived

### 7.2 Completeness
- Required sections exist
- No critical gaps

### 7.3 Dependencies
- All dependencies resolved
- No blocking issues

If any condition fails → trigger Global Stop Rule

---

## 8. Context Management (CRITICAL)

### Active Context
- Source artifact
- EXPORT_TO_WORD.md

### Reference Context
- Artifact naming rules
- Session Index
- ABBREVIATIONS.md

### Ignored Context
- outdated artifacts
- unrelated workflows

Agents must prevent context bleed.

---

## 9. Document Format (CRITICAL)

### 9.1 Target Format
- **Format:** Office Open XML (`.docx`), Word 2016+ / Microsoft 365 compatible
- **Compatibility:** Documents MUST open natively in Microsoft 365 without triggering Compatibility Mode
- **Conformance:** Transitional (ISO/IEC 29500:2008 Transitional)

### 9.2 Page Layout
- **Paper size:** Letter (8.5" × 11")
- **Orientation:** Portrait (unless content requires landscape)
- **Margins:** Narrow — 0.5" top, 0.5" bottom, 0.5" left, 0.5" right

### 9.3 Typography
- **Body text:** Atkinson Hyperlegible Next, 11pt, Regular
- **Heading 1:** Atkinson Hyperlegible Next, 16pt, Bold
- **Heading 2:** Atkinson Hyperlegible Next, 13pt, Bold
- **Heading 3:** Atkinson Hyperlegible Next, 11pt, Bold
- **Table text:** Atkinson Hyperlegible Next, 10pt, Regular
- **Header/Footer text:** Atkinson Hyperlegible Next, 9pt, Regular
- **Line spacing:** 1.15 (body), 1.0 (tables)

### 9.4 Header & Footer (REQUIRED)

**Header (every page):**
- Left-aligned: Document title
- Right-aligned: `Page X of Y | Rev. [XX]`

**Footer (every page):**
- Left-aligned: Full file path of the exported `.docx`

---

## 10. Transformation Rules

### 10.1 Content Integrity
- Preserve all required content
- Do not alter meaning
- Do not remove sections

### 10.2 Document Structure

The `.docx` must include:

- Title
- Metadata section (Project, Version, Date, Status)
- Section headers
- Subsections
- Tables where applicable
- Lists where applicable

### 10.3 Heading Mapping
- Level 1 → Document Title (Heading 1)
- Level 2 → Section Header (Heading 2)
- Level 3 → Subsection Header (Heading 3)

### 10.4 Formatting Rules
- Use Word-native heading styles
- Use standard paragraph text (Atkinson Hyperlegible Next 11pt)
- Use simple bullet lists
- Use clean tables with light gray header row (#F2F2F2)
- No background shading on body text
- No dark-mode artifacts
- No embedded UI styling
- No colored borders or accents

### 10.5 Tables
- Must be preserved
- Must remain readable
- Header row: bold, light gray background (#F2F2F2)
- No complex styling

### 10.6 Spacing
- Single blank line between sections
- No excessive whitespace

---

## 11. Technical Implementation (CRITICAL)

### 11.1 Library
- Use `python-docx` for `.docx` generation
- Minimum version: 0.8.11+

### 11.2 Compatibility Mode Prevention
Agents MUST set the document compatibility version to Word 2016+ (Word 16) to prevent Compatibility Mode. After creating the document object, apply:

```python
from docx.oxml.ns import qn

# Remove any existing compatibility settings
compat = doc.settings.element.find(qn('w:compat'))
if compat is not None:
    doc.settings.element.remove(compat)

# Create new compat element targeting Word 16 (Office 365)
compat = OxmlElement('w:compat')
compat_setting = OxmlElement('w:compatSetting')
compat_setting.set(qn('w:name'), 'compatibilityMode')
compat_setting.set(qn('w:uri'), 'http://schemas.microsoft.com/office/word')
compat_setting.set(qn('w:val'), '16')  # Word 2016+ / Office 365
compat.append(compat_setting)
doc.settings.element.append(compat)
```

### 11.3 Font Handling
- Set `Atkinson Hyperlegible Next` as the default font on the document's `style.font` for Normal, Heading 1, Heading 2, Heading 3, and table styles
- If the font is not installed on the rendering machine, Word will substitute automatically — this is acceptable

### 11.4 Margin Configuration
```python
from docx.shared import Inches

for section in doc.sections:
    section.top_margin = Inches(0.5)
    section.bottom_margin = Inches(0.5)
    section.left_margin = Inches(0.5)
    section.right_margin = Inches(0.5)
```

---

## 12. Naming Dependency (CRITICAL)

Export naming must reference ABBREVIATIONS.md.

ABBREVIATIONS.md is a required dependency for all exported artifacts.

If ABBREVIATIONS.md is unavailable → STOP and trigger Global Stop Rule.

---

## 13. Export Artifact Creation

### Naming Convention (REQUIRED)

Exported files must use ABBREVIATIONS.md.

Format:

[Project]-[SourceArtifactAbbrev]-v[##]-[StatusAbbrev].docx

### Examples

ORG-ImpPlan-v01-Actv.docx
ORG-TaskList-v02-Actv.docx

### Rules
- Must use approved abbreviations
- Must not use full artifact names
- Must follow versioning rules
- Must remain readable and unambiguous

---

## 14. Naming Validation (CRITICAL)

Before generating the `.docx` file, agents must verify:

- source artifact abbreviation exists in ABBREVIATIONS.md
- export artifact abbreviation exists in ABBREVIATIONS.md
- status abbreviation exists in ABBREVIATIONS.md
- naming format matches required structure
- no ambiguity exists in the generated file name

If validation fails → STOP and report the error.

---

## 15. Output Requirements (CRITICAL)

The exported file must be:

- complete
- readable in Microsoft 365 without Compatibility Mode
- free of formatting artifacts
- structurally consistent
- suitable for sharing
- using Atkinson Hyperlegible Next throughout

---

## 16. Post-Export Validation (CRITICAL)

Agents must verify:

- file successfully created
- document opens without Compatibility Mode warning
- document structure correct
- content intact
- formatting clean (Atkinson Hyperlegible Next, narrow margins, header/footer present)
- file name matches ABBREVIATIONS.md and export naming rules

---

## 17. Completion Evidence (CRITICAL)

Export is complete only when:

- `.docx` file exists
- file passes validation
- Artifact Index updated

Agents must report:

- file name
- source artifact
- version
- confirmation of success

---

## 18. Tracking Requirements (CRITICAL)

Agents must update Artifact Index:

Fields:

- Artifact Name
- Type: WordExport
- Status
- Version
- Related Interaction (R###)
- Summary

---

## 19. Anti-Patterns (STRICTLY PROHIBITED)

- requiring manual copy/paste
- exporting raw markdown
- preserving dark mode formatting
- overwriting source artifact
- exporting outdated versions
- skipping naming validation
- skipping validation
- skipping Artifact Index update
- producing documents that open in Compatibility Mode
- using Calibri or other default fonts instead of Atkinson Hyperlegible Next
- omitting header or footer
- using standard or wide margins instead of narrow (0.5")

---

## 20. Failure Handling

If export fails:

- STOP
- identify failure point
- report issue
- do not mark complete

---

## 21. System Integration

This specification must operate with:

- AGENTS.md
- ABBREVIATIONS.md
- Artifact System
- Tracking System
- Workflows

Export behavior must remain consistent across all artifact types.

---
