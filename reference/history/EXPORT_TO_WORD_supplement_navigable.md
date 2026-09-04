# EXPORT_TO_WORD — Supplement: Navigable Reference Documents

**Type:** Formatting supplement
**Governing specification:** `EXPORT_TO_WORD_production.md`
**Version:** 1.0
**Status:** Active

---

## 1. Precedence and Scope

### 1.1 Precedence

`EXPORT_TO_WORD_production.md` is the governing specification. It defines the export process, skill invocation, pre- and post-export validation, naming, tracking, and failure handling. **Nothing in this supplement overrides any of that.**

This supplement adds formatting requirements for one class of document. Where it names a base-spec section, it either **replaces** that section's formatting values or **adds** to them. Everything not named here follows the base spec unchanged.

### 1.2 When this supplement applies

Apply to artifacts that are **read front to back** and **cited by clause**:

- WorkflowSpecification
- ImplementationPlan
- Any artifact intended for onboarding or as a standard of practice

Do **not** apply to short operational artifacts — TaskList, ChangeSummary, ValidationReport — where numbering and a table of contents add overhead without benefit.

### 1.3 What this supplement changes

| Base spec section | Effect |
|:---|:---|
| §9.2 Page Layout | Advisory only — see §7 |
| §9.3 Typography | **Replaced** — see §2 |
| §10.3 Heading Mapping | **Replaced** — see §5 |
| §10.4 Formatting Rules | Retained; one clarification in §2.3 |
| §16 Post-Export Validation | **Extended** — see §8 |
| §19 Anti-Patterns | **Extended** — see §9 |
| *(new)* | Heading numbering §3, TOC §4, named styles §6 |

---

## 2. Typography — replaces base §9.3

### 2.1 Why the base scale is insufficient here

The base spec defines three heading levels at 16 / 13 / 11pt against 11pt body. **Heading 3 is the same size as body text**, and only weight distinguishes it. In a short artifact this is fine. In a document read front to back, it produces a hierarchy the reader cannot navigate — every level below the second reads as emphasis rather than structure.

### 2.2 Required scale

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

Typeface, line spacing, and font-substitution behavior are unchanged from base §9.3 and §11.3.

### 2.3 Heading paragraph properties

| Property | H1 | H2 | H3 | H4 | H5 |
|:---|:---|:---|:---|:---|:---|
| Space before | 24pt | 16pt | 12pt | 8pt | 8pt |
| Space after | 6pt | 4pt | 4pt | 2pt | 2pt |
| Keep with next | ✅ | ✅ | ✅ | ✅ | ✅ |
| Keep lines together | ✅ | ✅ | ✅ | ✅ | ✅ |
| Left indent | 0" | 0" | 0" | 0" | 0" |

**Headings must never carry a left indent.** An indented heading renders as a ragged staircase in the Navigation pane and consumes line width at depth. This is consistent with base §10.4's prohibition on embedded UI styling.

---

## 3. Heading Numbering — new

Headings carry continuous outline numbers so any clause is citable in meetings, task comments, and reviews.

| Level | Format | Renders as |
|:---|:---|:---|
| Heading 1 | `%1.` | **3.** Running a Project |
| Heading 2 | `%1.%2` | **3.2** Creating the Project |
| Heading 3 | `%1.%2.%3` | **3.2.1** Naming the Project |
| Heading 4 | `%1.%2.%3.%4` | **3.2.1.1** Portfolio Enrollment |
| Heading 5 | *(unnumbered)* | — |

**Requirements:**

- Implemented as a **multilevel list bound to the heading styles**. Numbers typed as literal text do not renumber when sections move and are prohibited (§9).
- Number suffix must be **space**, not tab: `<w:suff w:val="space"/>`. A tab pushes heading text progressively right at each level.
- Level indent and hanging indent both `0`.
- Numbering restarts at each Heading 1.

Implementation: §10.2.

---

## 4. Table of Contents — new

Every export under this supplement includes a TOC field showing **four levels**, hyperlinked, with right-aligned page numbers.

Field code: `TOC \o "1-4" \h \z \u`

The field is inserted unpopulated; Word populates it when the reader updates fields. **Agents must not generate TOC text manually** — a hand-built TOC does not update and will drift from the document.

Implementation: §10.3.

---

## 5. Heading Mapping — replaces base §10.3

| Markdown | Word style | Numbered |
|:---|:---|:---|
| `#` | Heading 1 | ✅ |
| `##` | Heading 2 | ✅ |
| `###` | Heading 3 | ✅ |
| `####` | Heading 4 | ✅ |
| `#####` | Heading 5 | ❌ |

Five levels supported, four numbered. Heading 5 exists for occasional sub-items and stays outside the citation scheme.

Base §10.3 maps `#` to a document title. Under this supplement the title comes from the artifact's title block (base §10.2), and `#` is a Part or major section.

---

## 6. Named Styles — new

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

Shading uses base §10.4's `#F2F2F2`. No color is introduced; hierarchy is carried by size and weight only, per base §10.4.

---

## 7. Page Layout — advisory to base §9.2

The base spec requires 0.5" margins. At that setting the text measure is 7.5", which is roughly **98 characters per line** at 11pt. Comfortable reading is 45–75 characters; 90 is the practical ceiling.

For a document read front to back this is a real cost. **0.75" margins** yield a ≈85-character measure and materially improve legibility over 40+ pages.

This is an advisory, not an override. Agents may use 0.75" for artifacts in scope of this supplement. If the governing spec's 0.5" is treated as inviolable, retain it — the type scale in §2 does most of the work regardless.

---

## 8. Additional Formatting Rules

### 8.1 Tables — extends base §10.5

In addition to base requirements:

- **Header row must repeat across page breaks** (`w:tblHeader`). A multi-page table without a repeating header is unreadable after page one.
- Rows must not break across pages.
- Horizontal rules only — no vertical rules.

### 8.2 Single title block — clarifies base §10.2

The source artifact supplies exactly one title block. **Agents must not generate a second.** If the source markdown already carries Project / Version / Date / Status, use it as-is.

Observed failure: an export emitted its own `Project: / Version: / Date: / Status:` block above the source's existing `Date: / Status: / Scope:` block, producing duplicate metadata on page one.

### 8.3 Unconvertible constructs — new

GitHub-flavored callouts (`> [!IMPORTANT]`, `> [!WARNING]`, `> [!NOTE]`, `> [!CAUTION]`) have no Word equivalent and flatten into plain blockquotes.

Map them to `ORG Callout Label` + `ORG Callout`, and **report every converted location** in completion evidence (base §17).

---

## 9. Implementation

Base §11.1 requires `python-docx`. This supplement adds three implementation requirements.

### 9.1 Pandoc is prohibited

Do not use `pandoc --reference-doc` to satisfy this supplement. Pandoc rewrites the reference document's numbering definitions and silently drops elements including `<w:suff>`, breaking §3. Build programmatically per base §11.1.

*(Observed: two exports produced via pandoc lost the suffix element and, in one case, applied none of the reference document's styles at all.)*

### 9.2 Heading numbering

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

### 9.3 Table of contents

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

### 9.4 Repeating table headers

```python
def repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    th = OxmlElement('w:tblHeader'); th.set(qn('w:val'), 'true')
    trPr.append(th)
```

Apply to the first row of every table.

---

## 10. Additional Post-Export Validation — extends base §16

Run **in addition to** all base §16 checks. Verify inside the generated file, not by inspecting the source.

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

**Any failed check → STOP under base §20. Do not deliver the file.** Report which check failed.

Report S1–S9 results in completion evidence alongside base §17.

---

## 11. Cross-Reference Links — S9 Detail

### 11.1 Source Format

The markdown source uses inline anchor links for all internal cross-references:

```markdown
See [Communication](#communication) for details.
```

The export script must convert these to Word bookmark hyperlinks.

### 11.2 Export Requirements

1. **Bookmark creation:** For every `## Heading` and `### Subheading` in the source, create a Word bookmark on the corresponding heading paragraph. Bookmark names must be deterministic: lowercase, spaces replaced with underscores, special characters stripped. Example: `Communication`, `Capturing_External_Communication`.

2. **Hyperlink insertion:** For every `[Link Text](#anchor)` in the source body text, insert a Word hyperlink (`<w:hyperlink w:anchor="bookmark_name">`) pointing to the corresponding bookmark. The visible text is the link text from the markdown.

3. **Link validation (post-export):** After writing the .docx, the export script must verify that every `<w:hyperlink w:anchor>` in `word/document.xml` resolves to an existing bookmark. Report:
   - Total links found
   - Total bookmarks found
   - Any **broken links** (anchor does not match any bookmark)

4. **Broken link handling:** If any broken links are found, the export **must still complete** (do not abort), but the validation report must flag them as `[FAIL] S9`. The operator must fix the source markdown and re-export.

### 11.3 Link Maintenance

When sections are renamed or reordered in the markdown:
- Anchor links automatically track section names (not numbers)
- The export script re-derives bookmarks from current headings each time
- No manual bookmark management is required

---

## 12. Additional Anti-Patterns — extends base §19

- using `pandoc --reference-doc` to satisfy this supplement
- typing heading numbers as literal text rather than binding a multilevel list
- applying a left indent to any heading style
- defining a type scale where adjacent heading levels differ by 1pt or less, or where any heading matches body size
- generating table-of-contents text by hand instead of inserting a TOC field
- emitting a second title block when the source already carries one
- omitting `w:tblHeader` on tables that span pages
- delivering without running checks S1–S9
- hardcoding section numbers in cross-reference link text instead of using the heading name
- inserting Word cross-reference fields (`REF`) instead of bookmark hyperlinks — hyperlinks are simpler and more portable

---

## 13. Change Log

| Version | Date | Change |
|:---|:---|:---|
| 1.0 | 2026-08-25 | Initial supplement. Five-level type scale, heading numbering, TOC, ten named styles, eight added verification checks. |
| 1.1 | 2026-08-26 | Added S9: Cross-reference link validation. §11 details bookmark creation, hyperlink insertion, and post-export link validation. Two new anti-patterns added. |

