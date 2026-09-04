# Word Export — Production Specification

**Type:** Governing specification
**Version:** 2.0
**Status:** Active
**Location:** `agent-governance/reference/export_to_word.md`
**Supersedes:** `EXPORT_TO_WORD_production.md` (v1.x) and `EXPORT_TO_WORD_supplement_navigable.md` (v1.1)

This is the single, complete Word export specification. The former base spec and navigable supplement have been merged; both are archived and must not be referenced.

Invoked by the `/export-to-word` workflow. Read on demand — it is not part of the always-on contract load, and it is deliberately outside `rules/` because `build_agents.py` enforces a 12,000-character ceiling per rule file that this document exceeds.

---

## 1. Purpose

Define the governed process for exporting Antigravity artifacts into completed `.docx` files.

This specification ensures exports are:

- consistent
- traceable
- Word-compatible
- navigable — read front to back and citable by clause
- aligned with AGENTS.md

---

## 2. Supported Source Artifacts

- ImplementationPlan
- TaskList
- DecisionLog
- ValidationReport
- ChangeSummary
- WorkflowSpecification
- Any artifact intended for onboarding or as a standard of practice

**All exports are navigable exports.** Every artifact type receives the full treatment defined here — outline-numbered headings (§10), a table of contents (§11), the named style set (§12), and verification checks S1–S9 (§20.2). There is no reduced or "short artifact" profile.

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
- This specification (`agent-governance/reference/export_to_word.md`)

### Reference Context
- `agent-governance/reference/abbreviations.md`
- `agent-governance/rules/30_artifacts.md` — naming and artifact index
- Session Index

### Ignored Context
- outdated artifacts
- unrelated workflows
- the archived `EXPORT_TO_WORD_production.md` and `EXPORT_TO_WORD_supplement_navigable.md`
- anything under `knowledge/antigravity_governance/`, which is retired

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
- **Margins:** 0.75" top, bottom, left, right

At 0.5" margins the text measure is 7.5" — roughly 98 characters per line at 11pt. Comfortable reading is 45–75 characters and 90 is the practical ceiling, so 0.5" is a real cost in a document read front to back. 0.75" yields a ≈85-character measure.

0.5" margins remain permitted where an external constraint requires them; the type scale in §9.3 does most of the legibility work regardless. Narrower than 0.5" is prohibited.

### 9.3 Typography (CRITICAL)

**Typeface:** Atkinson Hyperlegible Next throughout.

| Element | Size | Weight | Color |
|:---|:---|:---|:---|
| Heading 1 | 18pt | Bold | `#1A1A1A` |
| Heading 2 | 15pt | Bold | `#1A1A1A` |
| Heading 3 | 12.5pt | Bold | `#1A1A1A` |
| Heading 4 | 11pt | Bold | `#1A1A1A` |
| Heading 5 | 11pt | Bold Italic | `#4A4A4A` |
| Body | 11pt | Regular | `#1A1A1A` |
| Table text | 10pt | Regular | `#1A1A1A` |
| Header / Footer | 9pt | Regular | `#4A4A4A` |
| Caption | 9.5pt | Italic | `#4A4A4A` |

**Line spacing:** 1.15 (body), 1.0 (tables).

A three-level 16 / 13 / 11pt scale is insufficient: Heading 3 matches body size and only weight distinguishes it, so every level below the second reads as emphasis rather than structure. Adjacent heading levels must differ by more than 1pt, and no heading may match body size.

### 9.4 Heading Paragraph Properties

| Property | H1 | H2 | H3 | H4 | H5 |
|:---|:---|:---|:---|:---|:---|
| Space before | 24pt | 16pt | 12pt | 8pt | 8pt |
| Space after | 6pt | 4pt | 4pt | 2pt | 2pt |
| Keep with next | ✅ | ✅ | ✅ | ✅ | ✅ |
| Keep lines together | ✅ | ✅ | ✅ | ✅ | ✅ |
| Left indent | 0" | 0" | 0" | 0" | 0" |

**Headings must never carry a left indent.** An indented heading renders as a ragged staircase in the Navigation pane and consumes line width at depth. This is consistent with §13.4's prohibition on embedded UI styling.

### 9.5 Header & Footer (REQUIRED)

**Header (every page):**
- Left-aligned: Document title
- Right-aligned: `Page X of Y | Rev. [XX]`

**Footer (every page):**
- Left-aligned: Full file path of the exported `.docx`

---

## 10. Heading Numbering (CRITICAL)

Headings carry continuous outline numbers so any clause is citable in meetings, task comments, and reviews.

| Level | Format | Renders as |
|:---|:---|:---|
| Heading 1 | `%1.` | **3.** Running a Project |
| Heading 2 | `%1.%2` | **3.2** Creating the Project |
| Heading 3 | `%1.%2.%3` | **3.2.1** Naming the Project |
| Heading 4 | `%1.%2.%3.%4` | **3.2.1.1** Portfolio Enrollment |
| Heading 5 | *(unnumbered)* | — |

**Requirements:**

- Implemented as a **multilevel list bound to the heading styles**. Numbers typed as literal text do not renumber when sections move and are prohibited (§23).
- Number suffix must be **space**, not tab: `<w:suff w:val="space"/>`. A tab pushes heading text progressively right at each level.
- Level indent and hanging indent both `0`.
- Numbering restarts at each Heading 1.

Implementation: §15.5.

---

## 11. Table of Contents (CRITICAL)

Every export includes a TOC field showing **four levels**, hyperlinked, with right-aligned page numbers.

Field code: `TOC \o "1-4" \h \z \u`

The field is inserted unpopulated; Word populates it when the reader updates fields. **Agents must not generate TOC text manually** — a hand-built TOC does not update and will drift from the document.

Implementation: §15.6.

---

## 12. Named Styles (REQUIRED)

Prefix all custom styles with `ORG ` so they group in the Word style gallery.

| Style | Type | Definition | Purpose |
|:---|:---|:---|:---|
| `ORG Example Label` | Paragraph | Indent 0.5", 10.5pt bold italic, 2pt after, keep with next | The word *Example* introducing a worked case |
| `ORG Example` | Paragraph | Indent 0.5", 10.5pt, `#4A4A4A` | Worked examples using real strings |
| `ORG Callout Label` | Paragraph | Indent 0.25", 9.5pt bold all-caps, shading `#F2F2F2` | `IMPORTANT` / `WARNING` / `DO NOT` |
| `ORG Callout` | Paragraph | Indent 0.25", shading `#F2F2F2` | Rules that break something when ignored |
| `ORG Literal` | **Character** | Consolas 10pt | Field names, status values, exact task names, paths |
| `ORG Term` | Paragraph | Bold, keep with next | Glossary term |
| `ORG Term Def` | Paragraph | Indent 0.35" | Glossary definition |
| `ORG Table Text` | Paragraph | 10pt, 1.0 line, 2pt after | Table body |
| `ORG Table Head` | Paragraph | 10pt bold, shading `#F2F2F2` | Table header row |
| `ORG Caption` | Paragraph | 9.5pt italic, centered, `#4A4A4A` | Figure and table captions |

`ORG Literal` **must** be a character style — it applies inline within a sentence, not to a whole paragraph.

Shading uses `#F2F2F2` per §13.4. No color is introduced; hierarchy is carried by size and weight only.

---

## 13. Transformation Rules

### 13.1 Content Integrity
- Preserve all required content
- Do not alter meaning
- Do not remove sections

### 13.2 Document Structure

The `.docx` must include:

- Title
- Metadata section (Project, Version, Date, Status)
- Table of contents (§11)
- Section headers
- Subsections
- Tables where applicable
- Lists where applicable

**Single title block.** The source artifact supplies exactly one title block. **Agents must not generate a second.** If the source markdown already carries Project / Version / Date / Status, use it as-is.

*Observed failure:* an export emitted its own `Project: / Version: / Date: / Status:` block above the source's existing `Date: / Status: / Scope:` block, producing duplicate metadata on page one.

### 13.3 Heading Mapping

| Markdown | Word style | Numbered |
|:---|:---|:---|
| `#` | Heading 1 | ✅ |
| `##` | Heading 2 | ✅ |
| `###` | Heading 3 | ✅ |
| `####` | Heading 4 | ✅ |
| `#####` | Heading 5 | ❌ |

Five levels supported, four numbered. Heading 5 exists for occasional sub-items and stays outside the citation scheme.

The document title comes from the artifact's title block (§13.2). `#` is therefore a Part or major section, **not** the document title.

### 13.4 Formatting Rules
- Use Word-native heading styles
- Use standard paragraph text (Atkinson Hyperlegible Next 11pt)
- Use simple bullet lists
- Use clean tables with light gray header row (`#F2F2F2`)
- No background shading on body text
- No dark-mode artifacts
- No embedded UI styling
- No colored borders or accents

### 13.5 Tables
- Must be preserved
- Must remain readable
- Header row: bold, light gray background (`#F2F2F2`)
- **Header row must repeat across page breaks** (`w:tblHeader`) — a multi-page table without a repeating header is unreadable after page one
- Rows must not break across pages
- Horizontal rules only — no vertical rules
- No complex styling

### 13.6 Spacing
- Single blank line between sections
- No excessive whitespace

### 13.7 Unconvertible Constructs

GitHub-flavored callouts (`> [!IMPORTANT]`, `> [!WARNING]`, `> [!NOTE]`, `> [!CAUTION]`) have no Word equivalent and flatten into plain blockquotes.

Map them to `ORG Callout Label` + `ORG Callout`, and **report every converted location** in completion evidence (§21).

---

## 14. Cross-Reference Links

### 14.1 Source Format

The markdown source uses inline anchor links for all internal cross-references:

```markdown
See [Communication](#communication) for details.
```

The export script must convert these to Word bookmark hyperlinks.

### 14.2 Export Requirements

1. **Bookmark creation:** For every `## Heading` and `### Subheading` in the source, create a Word bookmark on the corresponding heading paragraph. Bookmark names must be deterministic: lowercase, spaces replaced with underscores, special characters stripped. Example: `Communication`, `Capturing_External_Communication`.

2. **Hyperlink insertion:** For every `[Link Text](#anchor)` in the source body text, insert a Word hyperlink (`<w:hyperlink w:anchor="bookmark_name">`) pointing to the corresponding bookmark. The visible text is the link text from the markdown.

3. **Link validation (post-export):** After writing the `.docx`, the export script must verify that every `<w:hyperlink w:anchor>` in `word/document.xml` resolves to an existing bookmark. Report:
   - Total links found
   - Total bookmarks found
   - Any **broken links** (anchor does not match any bookmark)

4. **Broken link handling:** If any broken links are found, the export **must still complete** (do not abort), but the validation report must flag them as `[FAIL] S9`. The operator must fix the source markdown and re-export.

### 14.3 Link Maintenance

When sections are renamed or reordered in the markdown:

- Anchor links automatically track section names (not numbers)
- The export script re-derives bookmarks from current headings each time
- No manual bookmark management is required

---

## 15. Technical Implementation (CRITICAL)

### 15.1 Library

- Use `python-docx` for `.docx` generation
- Minimum version: 0.8.11+

**Pandoc is prohibited.** Do not use `pandoc --reference-doc` to satisfy this specification. Pandoc rewrites the reference document's numbering definitions and silently drops elements including `<w:suff>`, breaking §10. Build programmatically.

*(Observed: two exports produced via pandoc lost the suffix element and, in one case, applied none of the reference document's styles at all.)*

### 15.2 Compatibility Mode Prevention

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

### 15.3 Font Handling

- Set `Atkinson Hyperlegible Next` as the default font on the document's `style.font` for Normal, Heading 1 through Heading 5, and table styles
- If the font is not installed on the rendering machine, Word will substitute automatically — this is acceptable

### 15.4 Margin Configuration

```python
from docx.shared import Inches

for section in doc.sections:
    section.top_margin = Inches(0.75)
    section.bottom_margin = Inches(0.75)
    section.left_margin = Inches(0.75)
    section.right_margin = Inches(0.75)
```

### 15.5 Heading Numbering

`python-docx` has no high-level API for binding a multilevel list to heading styles. Inject the XML after saving.

```python
import re, zipfile, shutil, os, tempfile

ABSTRACT_ID = '900'
FORMATS = [('Heading1', '%1.'), ('Heading2', '%1.%2'),
           ('Heading3', '%1.%2.%3'), ('Heading4', '%1.%2.%3.%4')]

def _abstract_num():
    lvls = []
    for i, (style, fmt) in enumerate(FORMATS):
        lvls.append(
            f'<w:lvl w:ilvl="{i}"><w:start w:val="1"/><w:numFmt w:val="decimal"/>'
            f'<w:pStyle w:val="{style}"/><w:suff w:val="space"/>'
            f'<w:lvlText w:val="{fmt}"/><w:lvlJc w:val="left"/>'
            f'<w:pPr><w:ind w:left="0" w:firstLine="0"/></w:pPr></w:lvl>')
    for i in range(4, 9):
        lvls.append(
            f'<w:lvl w:ilvl="{i}"><w:start w:val="1"/><w:numFmt w:val="none"/>'
            f'<w:suff w:val="nothing"/><w:lvlText w:val=""/><w:lvlJc w:val="left"/>'
            f'<w:pPr><w:ind w:left="0" w:firstLine="0"/></w:pPr></w:lvl>')
    return (f'<w:abstractNum w:abstractNumId="{ABSTRACT_ID}">'
            f'<w:multiLevelType w:val="multilevel"/>'
            f'<w:name w:val="ORG Heading Numbers"/>{"".join(lvls)}</w:abstractNum>')

# Schema order inside w:pPr — numPr must precede all of these
_AFTER = ['pBdr','shd','tabs','suppressAutoHyphens','spacing','ind',
          'contextualSpacing','jc','outlineLvl','textAlignment']

def _patch_styles(xml):
    for i, (style, _) in enumerate(FORMATS):
        m = re.search(r'<w:style [^>]*w:styleId="%s"[^>]*>.*?</w:style>' % style, xml, re.S)
        if not m:
            raise RuntimeError(f'{style} not defined before patching')
        blk = m.group(0)
        npr = f'<w:numPr><w:ilvl w:val="{i}"/><w:numId w:val="{ABSTRACT_ID}"/></w:numPr>'
        pm = re.search(r'<w:pPr>(.*?)</w:pPr>', blk, re.S)
        if pm:
            inner = pm.group(1)
            hits = [inner.find('<w:'+t) for t in _AFTER if inner.find('<w:'+t) != -1]
            pos = min(hits) if hits else len(inner)
            blk2 = blk[:pm.start(1)] + inner[:pos] + npr + inner[pos:] + blk[pm.end(1):]
        else:
            blk2 = blk.replace('<w:rPr>', f'<w:pPr>{npr}</w:pPr><w:rPr>', 1)
        xml = xml[:m.start()] + blk2 + xml[m.end():]
    return xml

def apply_heading_numbering(path):
    """Call AFTER doc.save(path)."""
    tmp = tempfile.mkdtemp()
    with zipfile.ZipFile(path) as z:
        z.extractall(tmp)

    npath = os.path.join(tmp, 'word', 'numbering.xml')
    if not os.path.exists(npath):
        raise RuntimeError('numbering.xml absent — see note below')
    n = open(npath, encoding='utf-8').read()
    a = _abstract_num()
    num = f'<w:num w:numId="{ABSTRACT_ID}"><w:abstractNumId w:val="{ABSTRACT_ID}"/></w:num>'
    n = (n.replace('<w:abstractNum', a + '<w:abstractNum', 1)
         if '<w:abstractNum' in n else n.replace('</w:numbering>', a + '</w:numbering>'))
    n = n.replace('</w:numbering>', num + '</w:numbering>')
    open(npath, 'w', encoding='utf-8').write(n)

    spath = os.path.join(tmp, 'word', 'styles.xml')
    s = open(spath, encoding='utf-8').read()
    open(spath, 'w', encoding='utf-8').write(_patch_styles(s))

    os.remove(path)
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        for root, _, files in os.walk(tmp):
            for f in files:
                full = os.path.join(root, f)
                z.write(full, os.path.relpath(full, tmp))
    shutil.rmtree(tmp)
```

> **IMPORTANT**
> `word/numbering.xml` exists only if the document already contains at least one numbered list. Add one throwaway numbered paragraph during the build and delete it before saving, or create the numbering part explicitly. Otherwise `apply_heading_numbering` raises.

Two schema constraints the code above encodes — both silently corrupt the file if violated:

- Inside `w:lvl`, element order is `start → numFmt → pStyle → suff → lvlText → lvlJc → pPr`
- Inside `w:pPr`, `numPr` must precede `pBdr`, `shd`, `spacing`, `ind`, `jc`, and `outlineLvl`

### 15.6 Table of Contents

```python
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

def add_toc(doc, levels='1-4'):
    r = doc.add_paragraph().add_run()
    begin = OxmlElement('w:fldChar'); begin.set(qn('w:fldCharType'), 'begin')
    instr = OxmlElement('w:instrText'); instr.set(qn('xml:space'), 'preserve')
    instr.text = f'TOC \\o "{levels}" \\h \\z \\u'
    sep = OxmlElement('w:fldChar'); sep.set(qn('w:fldCharType'), 'separate')
    txt = OxmlElement('w:t'); txt.text = 'Right-click and choose Update Field.'
    end = OxmlElement('w:fldChar'); end.set(qn('w:fldCharType'), 'end')
    for el in (begin, instr, sep, txt, end):
        r._r.append(el)
```

### 15.7 Repeating Table Headers

```python
def repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    th = OxmlElement('w:tblHeader'); th.set(qn('w:val'), 'true')
    trPr.append(th)
```

Apply to the first row of every table.

---

## 16. Naming Dependency (CRITICAL)

Export naming must reference ABBREVIATIONS.md.

ABBREVIATIONS.md is a required dependency for all exported artifacts.

If ABBREVIATIONS.md is unavailable → STOP and trigger Global Stop Rule.

---

## 17. Export Artifact Creation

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

## 18. Naming Validation (CRITICAL)

Before generating the `.docx` file, agents must verify:

- source artifact abbreviation exists in ABBREVIATIONS.md
- export artifact abbreviation exists in ABBREVIATIONS.md
- status abbreviation exists in ABBREVIATIONS.md
- naming format matches required structure
- no ambiguity exists in the generated file name

If validation fails → STOP and report the error.

---

## 19. Output Requirements (CRITICAL)

The exported file must be:

- complete
- readable in Microsoft 365 without Compatibility Mode
- free of formatting artifacts
- structurally consistent
- suitable for sharing
- navigable — numbered headings, working TOC, resolving cross-references
- using Atkinson Hyperlegible Next throughout

---

## 20. Post-Export Validation (CRITICAL)

Verify inside the generated file, not by inspecting the source.

### 20.1 Document Checks

- file successfully created
- document opens without Compatibility Mode warning
- document structure correct
- content intact
- formatting clean (Atkinson Hyperlegible Next, correct margins, header/footer present)
- file name matches ABBREVIATIONS.md and export naming rules

### 20.2 Structural Checks S1–S9

| # | Check | Where | Expected |
|:--|:---|:---|:---|
| S1 | Heading numbering bound | `word/numbering.xml` | 4 × `<w:pStyle w:val="Heading[1-4]"/>` |
| S2 | Suffix is space, not tab | `word/numbering.xml` | 4 × `<w:suff w:val="space"/>` |
| S3 | Heading styles linked to list | `word/styles.xml` | 4 × `<w:numId w:val="900"/>` |
| S4 | Type scale applied | `word/styles.xml` | Heading1 `w:sz` = `36` |
| S5 | TOC field present | `word/document.xml` | `TOC \o "1-4"` |
| S6 | Named styles present | `word/styles.xml` | 10 styleIds beginning `ORG` |
| S7 | Headings not indented | `word/styles.xml` | no `w:ind w:left` > 0 on Heading1–5 |
| S8 | Single title block | `word/document.xml` | Project/Version/Date/Status appears once |
| S9 | Cross-reference links valid | `word/document.xml` | All `<w:hyperlink w:anchor>` resolve to an existing bookmark |

**Any failed check → STOP under §24. Do not deliver the file.** Report which check failed.

S9 is the exception: per §14.2(4) a broken link does not abort the export, but must be reported as `[FAIL] S9` for the operator to fix at source.

Report S1–S9 results in completion evidence (§21).

---

## 21. Completion Evidence (CRITICAL)

Export is complete only when:

- `.docx` file exists
- file passes validation
- Artifact Index updated

Agents must report:

- file name
- source artifact
- version
- results of checks S1–S9
- every GitHub-flavored callout converted under §13.7, with location
- confirmation of success

---

## 22. Tracking Requirements (CRITICAL)

Agents must update Artifact Index:

Fields:

- Artifact Name
- Type: WordExport
- Status
- Version
- Related Interaction (R###)
- Summary

---

## 23. Anti-Patterns (STRICTLY PROHIBITED)

**Process**

- requiring manual copy/paste
- exporting raw markdown
- overwriting source artifact
- exporting outdated versions
- skipping naming validation
- skipping validation
- skipping Artifact Index update
- delivering without running checks S1–S9
- using `pandoc --reference-doc` to satisfy this specification

**Formatting**

- producing documents that open in Compatibility Mode
- using Calibri or other default fonts instead of Atkinson Hyperlegible Next
- omitting header or footer
- using margins narrower than 0.5" or wider than 0.75"
- preserving dark mode formatting
- defining a type scale where adjacent heading levels differ by 1pt or less, or where any heading matches body size
- applying a left indent to any heading style

**Structure**

- typing heading numbers as literal text rather than binding a multilevel list
- generating table-of-contents text by hand instead of inserting a TOC field
- emitting a second title block when the source already carries one
- omitting `w:tblHeader` on tables that span pages
- hardcoding section numbers in cross-reference link text instead of using the heading name
- inserting Word cross-reference fields (`REF`) instead of bookmark hyperlinks — hyperlinks are simpler and more portable

---

## 24. Failure Handling

If export fails:

- STOP
- identify failure point
- report issue
- do not mark complete

---

## 25. System Integration

This specification must operate with:

- AGENTS.md
- ABBREVIATIONS.md
- Artifact System
- Tracking System
- Workflows

Export behavior must remain consistent across all artifact types.

---

## 26. Change Log

| Version | Date | Change |
|:---|:---|:---|
| 1.0 | — | Base production specification. |
| 1.0 (supplement) | 2026-08-25 | Navigable supplement: five-level type scale, heading numbering, TOC, ten named styles, eight added verification checks. |
| 1.1 (supplement) | 2026-08-26 | Added S9: cross-reference link validation, bookmark creation and hyperlink insertion. Two new anti-patterns. |
| 2.0 | 2026-09-04 | **Merged.** Base specification and navigable supplement combined into this single governing file. The navigable formatting requirements now apply to **all** artifact types — the prior TaskList / ChangeSummary / ValidationReport exclusion is removed. Default margins changed from 0.5" to 0.75" (0.5" permitted where required). Both source files archived. |

---
