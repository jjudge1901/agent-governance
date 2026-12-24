---
project: governance
topic:   word-export
type:    handoff
status:  superseded
version: "02"
created: 2026-09-04
updated: 2026-09-04
tool:    claude-cowork
r_id:    R1
---

# Word Export Rework — Handoff

**Read this first if you are picking up the Word export work.** It covers what was
changed, what was decided and why, what is still open, and what not to touch.

Written from a Cowork session on 2026-09-04. Cowork runs in Anthropic's cloud and
does **not** load `~/.gemini/GEMINI.md`, so a new Cowork chat starts with no
knowledge of the operating contract. Antigravity does load it. That asymmetry is
why this file exists.

---

## 1. Where things stand

### 1.1 Git

Repo: `C:\Users\<user>\.gemini\projects\agent-governance`
Remote: `https://github.com/jjudge1901/agent-governance.git`, branch `main`.

| | |
|:---|:---|
| Last commit | `1ddd2cb` — "Add Word export specification to reference/" |
| That commit contains | `reference/export_to_word.md` at **v2.0** only |
| Everything after it | **uncommitted** |

`git checkout -- scripts/ reference/` reverts all export work to `1ddd2cb`.
Nothing is in a broken state either way.

### 1.2 Files changed, uncommitted

**In the repo:**

| File | State |
|:---|:---|
| `scripts/export_to_word.py` | NEW — the exporter, ~700 lines |
| `reference/export_to_word.md` | spec v2.0 → **v2.2** |

**Outside the repo,** in `C:\Users\<user>\.gemini\.agent\workflows\` (Antigravity
slash commands; note this is under `.agent/`, which `rules/40_workspace.md` §2
calls a system folder):

| File | State |
|:---|:---|
| `export_to_word.md` | NEW — the `/export-to-word` command |
| `audit_artifacts.md` | rewritten against contract v7.2 |
| `convert.md` | Word output removed |
| `scripts/convert_export.py` | rejects `--format docx` |

**Samples for format review — now in TWO places, duplicated:**

- `C:\Users\<user>\.gemini\documents\_export_review\` (written by Claude)
- `C:\Users\<user>\.gemini\knowledge\antigravity_governance\artifacts\Claude outputs\` (copied there manually; slightly older)

Both are throwaway. Nothing references either. Note the second sits under
`knowledge/`, which `rules/40_workspace.md` §2 reserves for retrieval only.

They were generated from these sources, so they can be regenerated at any time:

| Sample | Source | Profile |
|:---|:---|:---|
| `ExhibitionImageSelectionWorkshop-Plan.docx` | `projects/project-b/asana_implementation_plan.md` | `reference` |
| `Session1-Agenda.docx` | `projects/project-b/03_workshop/session_1_agenda.md` | `brief` |
| `ImageSelectionWorkshop-Register.docx` | `projects/project-b/02_governance/risk_register.md` | `wide` |
| `PreWorkshopDiscovery-Questionnaire.docx` | `projects/project-b/03_workshop/pre_workshop_questionnaire.md` | `form` |

**Resolved:** the stale duplicate `artifacts/EXPORT_TO_WORD.md` (one revision behind
the repo copy) has been deleted. `artifacts/` now holds only `_Archive/` and
`Claude outputs/`.

### 1.3 Pre-existing work, unrelated, also uncommitted

`scripts/validate_pass.py` (modified), `traps/governance_trap-harness_spec.md` and
`traps/fixtures/brain_encoding_notes.md` (untracked). These are the **newest** files
in the repo and look like one unfinished session on the trap harness. **Not part of
this work — leave them alone**, but they are uncommitted and worth their own commit.

---

## 2. What was wrong, and the actual root cause

Five existing exports in `~/.gemini/documents/` were inspected. Every one differs
from every other:

| File | Body font | H1 / H3 | Margin | TOC | Numbered | Compat |
|:---|:---|:---|:---|:---|:---|:---|
| ORG-WrdExp-StratGoals-v01 | unset | 14 / 10pt | 1.25" | no | no | 14 |
| ORG-WrdExp-v02 | unset | 14 / 10pt | 1.25" | no | no | 14 |
| TENKINGS-ImpPlan-v04 | Calibri 10 | 14 / **14pt** | 0.98" | no | no | 14 |
| ASANA-ImpPlan-v01 | unset | 20 / 14pt | 1.0" | no | no | **12** |
| BRIGHTSIGN-SysDoc-ReEncode | unreadable by python-docx | — | — | — | — | — |

Compat 12 and 14 mean **all of them open in Compatibility Mode** — the exact thing
`EXPORT_TO_WORD.md` was written to prevent. TENKINGS has H1 and H3 both at 14pt, so
it has no visible hierarchy.

**Root cause: the format lived in prose.** Every export re-interpreted the spec, so
every export came out differently. Nobody chose those five formats; they are just
what each run happened to produce.

**The failed first fix:** merging the two spec files into one longer, stricter spec
(v2.0) made it worse. More prose means more to interpret, not less. A 15-page export
then took **22 minutes** because the agent authored a ~350-line exporter from scratch
on every run — and produced `ORG-SysDoc-v01-Appr.docx`, a name identifying nothing.

**The actual fix:** the format moved out of prose and into one script. Same document
now exports in **~1.2 seconds**, byte-identical every run.

---

## 3. Decisions, and why

| # | Decision | Why | Whose call |
|:--|:---|:---|:---|
| 1 | Merge `EXPORT_TO_WORD_production.md` + `..._supplement_navigable.md` into one spec | Jeff had to name both files in every prompt | Jeff |
| 2 | Navigable formatting applies to **all** artifact types | Removed the supplement's "short artifact" exemption | Jeff |
| 3 | Margins 0.5" → **0.75"** | Supplement argued 0.5" gives a ~98-char measure; 0.75" gives ~85. 0.5" still permitted | Claude — **flagged, not confirmed** |
| 4 | Exporter extracted to `scripts/export_to_word.py` | Per-run script authoring cost 22 min and produced a different document each time. `rules/40_workspace.md` §4 (script reuse) applied to exports | Claude, accepted implicitly |
| 5 | Filenames **derived from the document's H1**, not `ABBREVIATIONS.md` | See §4 below | Jeff — "we simplified the naming, AsanaMeeting-Process" |
| 6 | Word output removed from `/convert` entirely | "I only need one tool to convert word docs" | Jeff |
| 7 | `audit_artifacts.md` repointed to contract v7.2 | It referenced `AGENTS_v3.0.md` (moved to `archive/`) and `WORKSPACE_GUIDELINES.md` (retired at v7.2). Its restated rules had drifted and contradicted v7.1 naming | Jeff |
| 8 | Spec lives in `reference/`, not `rules/` | `build_agents.py` enforces a 12,000-char ceiling per rule file; the spec is ~28,000 and would fail the build | Claude |
| 9 | Four profiles — `reference`, `brief`, `wide`, `form` | Answering "do I need a script per doc type?" — no, one script with options, because separate scripts drift apart | **Claude, NOT approved — see §5** |

---

## 4. The naming decision (most important)

`ABBREVIATIONS.md` **contradicts itself**, which is why the old scheme produced
`ORG-SysDoc-v01-Appr.docx` for a meeting document:

- §3 Naming Structure: `[Project]-[ArtifactTypeAbbrev]-[Topic]-[StatusAbbrev]-v[##]`
- §9 Examples: `ORG-ImpPlan-v01-Actv.docx` — **no Topic**, status/version flipped

`rules/30_artifacts.md` §1 copied §9. The old spec copied §9. So **Topic — the only
field identifying which document it is — is absent from every scheme except §3.**
Two specs from the same project would collide.

Separately, the two type vocabularies are **disjoint**: `rules/30_artifacts.md` §1
has `plan tasks log notes handoff index corrections review spec decisions tests`;
`ABBREVIATIONS.md` §4 has `ImpPlan TaskList DecLog ValRpt ChgSum RiskReg ReqSum
DbgRpt SessIdx WrdExp SysDoc`. A document typed `spec` has no export abbreviation at
all — `SysDoc` was the nearest available, which is why it was chosen.

**Resolution:** derive from the document's H1. No lookup table.

| Document H1 | Filename |
|:---|:---|
| Asana Meeting Process | `AsanaMeeting-Process.docx` |
| GalleryApp Deployment Plan | `GalleryAppDeployment-Plan.docx` |
| Implementation Plan — Exhibition Image Selection Workshop | `ExhibitionImageSelectionWorkshop-Plan.docx` |
| Risk Register — Crestron NVX Rollout | `CrestronNVXRollout-Register.docx` |

Stopwords dropped; Title Case except deliberate internal capitals (`GalleryApp`,
`BrightSign`); a trailing type word becomes the `-Type` half; "Type — Subject" and
"Subject — subtitle" are distinguished. `--name` overrides.

**`ABBREVIATIONS.md` §3 vs §9 is still unresolved in the file itself.** It governs
anything named by hand. Worth fixing, not yet fixed.

---

## 5. Open decisions

```
[DECISION NEEDED] What happens to the uncommitted export work?
  A) Keep it — Jeff reviews the format, then commit
  B) Revert — git checkout -- scripts/ reference/, back to 1ddd2cb
  C) Keep the script, drop the four profiles — they were built unasked
  If unanswered: leave it. Uncommitted and harmless.
```

```
[DECISION NEEDED] Is the output format right?
  Jeff has not yet opened the samples. Specifically unconfirmed:
  - footer prints the full local path (C:\Users\<user>\...) on every page —
    leaks directory structure to anyone he sends a document to
  - 0.75" margins (changed from the spec's 0.5")
  - Atkinson Hyperlegible Next — unverified whether colleagues have it installed;
    Word substitutes silently if not
  - whether numbered headings and a 4-level TOC earn their place
  Every one is a one-line change in scripts/export_to_word.py.
```

```
[DECISION NEEDED] Slash command `name:` field — leading slash or not?
  The workflow files use `name: export-to-word`, with NO leading slash, matching
  Jeff's four pre-existing commands (audit-artifacts, Convert, switchboard,
  Artifax API). Jeff's own written instructions say `name: /My Command`.
  Untested. If /export-to-word does not appear in Antigravity's dropdown, add
  the leading slash to all workflow files — that is the first thing to try.
```

```
[DECISION NEEDED] The four legacy exports in documents/
  They cannot be "fixed" — a .docx is output, not source. They would have to be
  re-exported from markdown, and not all have a recoverable source.
  Leaning: leave them, re-export individually when next needed.
```

---

## 6. Environment facts a new session will not know

- **Contract is v7.2**, at `projects/agent-governance`. `AGENTS.md` there is
  GENERATED by `scripts/build_agents.py` — edit `AGENTS.core.md` and `rules/*.md`.
- **`knowledge/antigravity_governance/` is retired** and archived. Anything pointing
  into it is a finding. `rules/40_workspace.md` §2: `knowledge/` is retrieval-only,
  no governance files.
- **Superseded, do not read:** `AGENTS_v2.2` through `v5.1`, the `artifacts/v6.0/`
  folder (whose `AGENTS.md` was never built), `WORKSPACE_GUIDELINES.md`.
- **No `.claude` or `.codex` folder exists on this machine.** `SETUP.md` says
  `install.py` targets three tools; only the Antigravity target (`~/.gemini/GEMINI.md`)
  exists here. `python scripts/deploy_LLM_contract.py --doctor` will confirm.
- **Cowork ≠ Antigravity.** Cowork runs in the cloud and cannot read local config.
  Antigravity slash commands in `.agent/workflows/` do not exist for Cowork either.
- Cowork's connected folders this session: `knowledge/antigravity_governance` (+
  `artifacts`), `.agent/workflows`, `projects`, `documents`.
- **Cowork could not delete or move files on this machine** in this session — only
  read and write. Archiving the old governance files therefore meant writing copies
  and asking Jeff to delete the originals by hand. Expect the same limit.
- `/convert` still puts pandoc on PATH in its Step 5. That is deliberate — pandoc
  is still used for Markdown → PDF. Only `.docx` was removed.

---

## 7. Using the exporter

```
python scripts/export_to_word.py <input.md> [options]

  --profile {reference,brief,wide,form}   default: reference
  --name NAME              output basename; default derived from the H1
  --outdir DIR             default: alongside the source
  --rev REV                revision string in the page header (default 01)
  --status STATUS          optional status appended to the filename
  --keep-heading-numbers   keep literal numbers already in headings
  --check-only             verify an existing .docx, do not rebuild
  --list-profiles          print the four profiles and their settings
  --quiet
```

**Exit codes:** `0` written and verified · `1` a check failed, do not deliver ·
`2` bad input, usually a wrong path.

**Profiles** differ only in TOC, heading numbering, orientation, margin and line
spacing. Typography, the ten `ORG ` styles, header/footer and Word-16 compatibility
are shared and were verified identical across all four.

| Profile | For | TOC | Numbered | Page | Margin | Spacing |
|:---|:---|:---:|:---:|:---|:---|:---|
| `reference` | plans, workflows, specs, guides | yes | yes | portrait | 0.75" | 1.15 |
| `brief` | agendas, checklists, task lists | — | — | portrait | 0.75" | 1.15 |
| `wide` | matrices, registers, trackers | — | — | landscape | 0.5" | 1.0 |
| `form` | questionnaires, templates, handouts | — | — | portrait | 1.0" | 1.5 |

### Two behaviours that will otherwise surprise you

**Literal heading numbers are stripped by default.** Source headings like
`## 1. Purpose` would render as "1. 1. Purpose" once Word applies its own outline
numbering, so the script removes the literal number. `--keep-heading-numbers`
disables this. Stripping only happens in profiles that number (`reference`).

**Checks report `SKIP`, not `PASS`, when they do not apply.** S1–S3 and S5 test
heading numbering and the TOC, which only `reference` produces. A `SKIP` on a
`brief` export is expected. **S9 (cross-reference links) is non-fatal** — a broken
link is reported as `[FAIL] S9` but the export still completes, per spec §14.2;
it is fixed in the source markdown, not the .docx.

---

## 8. Do not

- **Do not use pandoc for `.docx`.** It rewrites numbering definitions and drops
  `<w:suff>`. `/convert` no longer offers Word; `convert_export.py` exits 2 on
  `--format docx`.
- **Do not write a new exporter.** Extend `scripts/export_to_word.py`. Authoring a
  fresh one is the 22-minute failure.
- **Do not build before asking.** The failure mode in this session, twice: a question
  was answered by building rather than by answering. Jeff's instruction going forward
  is BLUF responses aligned with `AGENTS.core.md` §3, one question at a time via §2.
- **Do not touch** `validate_pass.py` or `traps/` — unrelated unfinished work.
- **Do not commit** the export work until Jeff has reviewed the sample documents.

---

## 9. Verified vs unverified

**Verified** (command run, output seen):

- `python export_to_word.py <25k-word plan> --profile reference` → all checks passed, `real 0m1.2s`
- Four profiles produce identical shared core: font, 11pt body, H1 18pt / H3 12.5pt, 10 ORG styles, compat 16
- Naming derivation across 10 real and synthetic titles
- Generated `.docx` opens in python-docx: 60 headings, 7 tables, margins 0.75", zip intact
- `git log` → last commit `1ddd2cb`

**Unverified:**

- That any document opens correctly in actual Microsoft Word — never opened in Word
- That Atkinson Hyperlegible Next is installed anywhere it will be read
- That the format is what Jeff wants — he has not looked

---

## 10. Revision history

| Version | Date | Tool | R## | Change |
|:---|:---|:---|:---|:---|
| 01 | 2026-09-04 | claude-cowork | R1 | Created — Word export rework handoff |
| 02 | 2026-09-04 | claude-cowork | R3 | Audit against the full session. Added §7 exporter CLI, profiles table, heading-number stripping and SKIP/S9 semantics. Added open decision on the slash-command `name:` field. Corrected sample location (now duplicated in two folders) and recorded their sources. Noted the stale `artifacts/EXPORT_TO_WORD.md` is now deleted. Noted Cowork cannot delete files, and that pandoc remains for PDF. |
