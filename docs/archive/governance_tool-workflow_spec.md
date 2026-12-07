---
project: governance
topic:   tool-workflow
type:    spec
status:  superseded
version: "03"
created: 2026-09-04
updated: 2026-11-01
tool:    antigravity
r_id:    R10
---

# Tool Workflow — Antigravity, Claude Code, Cowork, Codex

> Codex runs on the home machine and is not installed here, so the capability table
> in §2 does not characterise it — `deploy_LLM_contract.py --doctor` reports
> `[codex] not installed on this machine`. It is covered in §3, which is about how
> each tool loads the contract, because `AGENTS.md` is generated for it.

How the tools divide work, how each one loads contract v8.0, and what moves
between them. Written after a Cowork session wrote into `knowledge/` and `.agent/`,
scattered duplicate outputs across two folders, and could not clean up after itself.

---

## 1. The one-line rule

**A claim needs its command and its output beside it — whoever makes it.**

That is N4, and it applies to every tool equally. Cowork is the one exception, and
not by rank: it cannot run a command at all, so it can never produce the evidence N4
asks for.

> **Corrected 2026-10-06.** Until this date §1 read *"Antigravity builds it. Claude
> Code proves it. Cowork drafts it. If you only remember one thing: only Claude Code
> may say a thing is verified. It is the only tool with a shell."* The second
> sentence is false. One Antigravity session issued **209 `run_command` calls**,
> including `git status`, `python -c`, `npx`, PowerShell cmdlets, `findstr`,
> `Copy-Item`, virtualenv activation and `gh repo create`. Antigravity has a full
> shell and uses it constantly. The division of labour below was derived from that
> false premise and has been corrected with it.
>
> **The operative workflow now lives in `rules/60_multi-agent.md`**, which every tool
> loads automatically. This spec remains the reference for the Cowork promotion
> protocol (§7), where files belong (§8), and how each tool loads the contract (§3).

---

## 2. Why the split is what it is

The roles are not preferences. They follow from what each tool can physically do.

| | Antigravity | Claude Code | Cowork |
|:---|:---|:---|:---|
| Reads contract automatically | **yes** | **yes** | **no — cloud** |
| Local files | full | full | connected folders only |
| Shell / can run scripts | **yes, full** | **yes, full** | **no** |
| Git | **yes** | **yes** | **no** |
| Can delete a file | yes | yes | **no** |
| Web browsing | yes | fetch/search | **yes, sandboxed** |
| Scheduled / unattended | no | no | **yes** |

Verified 2026-09-04 with `python scripts/install.py --doctor`:

```
[antigravity] C:\Users\<user>\.gemini\GEMINI.md · managed block present
[claude]      6 file(s) · all match the repo
[codex]       not installed on this machine
```

Two of the three already load the contract correctly. **The gap was only ever Cowork.**

---

## 3. How each tool loads contract v8.0

| Tool | Mechanism | Path | Automatic |
|:---|:---|:---|:---|
| **Antigravity** | managed block in one global file + 9 skills | `~/.gemini/GEMINI.md` + `~/.gemini/config/skills/` | yes |
| **Claude Code** | 7 copied rule files + 9 skills + an import line | `~/.claude/rules/` + `~/.claude/skills/` + `~/.claude/CLAUDE.md` | yes |
| **Codex** | one merged file | `~/.codex/AGENTS.md` | yes |
| **Cowork** | **manual — a Project instruction pointing at a README** | `~/Documents/cowork_inbox/README.md` | **no** |

`deploy_LLM_contract.py` maintains the first three. It cannot reach Cowork, because Cowork runs
in Anthropic's cloud and never sees this machine's config. That row is maintained by
hand and is the one most likely to rot.

### Setting up the Cowork row

Create a **Cowork Project** whose instructions say, verbatim:

```
Before acting on any prompt, read the file README.md in the connected folder
cowork_inbox and follow it for the whole session. It points to an operating
contract you are bound by. If you cannot reach it, say so before proceeding.
```

Then connect **only** `~/Documents/cowork_inbox`. Do not connect `~/.gemini`
read-write. If Cowork needs to read something in the workspace, connect that folder
read-only for the one session and disconnect it afterwards.

**Verify it loaded** with the quote test from `SETUP.md`: ask the tool to quote rule
**N11** verbatim. A loaded contract can be quoted; a summarised one cannot. Use the
newest rule — an older one can be reconstructed from training and gives a false pass.

---

## 4. Antigravity — primary. Authoring.

Everything that produces work: plans, drafts, project execution, the slash commands
in `.agent/workflows/`. Reads the contract natively and has the full workspace.

**Owns:** `~/.gemini/projects/*`, `documents/`, the slash commands.

**Hands to Claude Code when:** you want a second reading of its own work. Not
because of capability — both have a shell, git and subagents — but because a tool
reviewing its own output is the weakest kind of review. `rules/60_multi-agent.md`
rule 4 divides work by who started a file, which is a fact, rather than by tool
strength, which here is not a real distinction.

---

## 5. Verification and gap analysis — either local tool

Both Antigravity and Claude Code can turn an assertion into evidence: both have a
full shell. What follows is a practice, not a privilege, and whichever tool runs it
must paste what came back (N4).

The value is in *who* checks, not *which* tool. A tool re-reading its own work
confirms its own assumptions; a second tool reading the files cold does not.

### The verification battery

Run after any pass that touched governance or documents. Paste output verbatim.

```bash
python scripts/deploy_LLM_contract.py --check       # did an installed copy drift?
python scripts/build_agents.py --check  # is the merged AGENTS.md stale?
python scripts/deploy_LLM_contract.py --doctor      # machine state, remote, tree, tools
python scripts/validate_pass.py         # encoding, prose damage, dropped markers
git status --short                      # what actually changed
```

### Gap analysis — what this tool is uniquely good at

Cross-checking documents against each other and against the filesystem. Real
examples from the session that produced this file:

- The v7-buildout handoff claimed *"No `.claude` folder exists on this machine."*
  `--doctor` showed six files, all matching. The claim was stale.
- Both handoffs independently flagged `ABBREVIATIONS.md` §3 contradicting its own §9.
  Still unresolved in the file itself.
- The word-export handoff predicted the exporter footer leaked `C:\Users\<user>\...`.
  Reading the samples showed a cloud sandbox path instead — the bug is real
  ([`scripts/export_to_word.py:441`](../scripts/export_to_word.py)) but the samples
  did not demonstrate it, because Cowork generated them in the cloud.

**The pattern: a handoff written without a shell states things it could not check.**
Claude Code's job is to check them.

**Owns:** nothing by capability. Ownership follows `rules/60_multi-agent.md` rule 4 —
whoever started a file keeps editing it, unless the user says otherwise.

---

## 6. Cowork — tertiary. Research and drafting, in a sandbox.

Good at: web research, reading a pile of documents, first drafts, long unattended
tasks, work you want to check from your phone.

**Three hard limits, and every one of them has already caused damage:**

1. **Cannot read local config.** It does not know `knowledge/` is retrieval-only or
   that `.agent/` is a system folder — so it wrote into both.
2. **Cannot delete or move files.** Every mistake is permanent until a human clears
   it. This is why duplicate samples ended up in two folders.
3. **No shell, no git.** It cannot run `validate_pass.py` or any check. **It
   therefore cannot verify anything, ever** (N4). Anything it calls verified is an
   N4 violation by construction.

**Owns:** `~/Documents/cowork_inbox/` and nothing else on this machine.

---

## 7. Promotion — how work leaves the Cowork inbox

```
Cowork  ──drafts──>  cowork_inbox/drafts/  ──you read──>  promote?  ──> workspace
                             │                                 │
                             └── no ──> leave it; clear by hand ┘
```

1. Cowork writes to `cowork_inbox/drafts/` with the artifact header and an explicit
   `Unverified:` list.
2. You read it and decide.
3. **Antigravity or Claude Code promotes it** — verifies the claims with real
   commands, renames to the artifact scheme, commits under N1.
4. You clear the inbox copy by hand.

The inbox is a git repository. `git status` there shows exactly what Cowork added
since the last promotion — that is the audit trail.

**Nothing Cowork writes is authoritative until a contract-bound tool has promoted
it.** That single rule is what prevents the failure this document exists to answer.

---

## 8. Where things live

| Path | What | Who writes |
|:---|:---|:---|
| `~/.gemini/projects/agent-governance/` | the contract, source of truth | Antigravity, Claude Code |
| `~/.gemini/projects/*` | project work | Antigravity, Claude Code |
| `~/.gemini/documents/` | finished exports | Antigravity |
| `~/.gemini/knowledge/` | **retrieval only** — no governance, no working files | nobody, by hand |
| `~/.gemini/.agent/`, `config/` | **system folders** — tool state | nobody |
| `~/Documents/cowork_inbox/` | Cowork's sandbox | Cowork only |
| `~/Documents/cowork_quarantine/` | removed clutter, pending deletion | nobody |

**Never put a git repository in OneDrive.** This machine's shell `Documents` is
redirected to `OneDrive\Documents`; the inbox is
deliberately in the **local** `C:\Users\<user>\Documents` instead. A `.git` folder in
a synced drive corrupts on sync races, and Files On-Demand can hand a tool an empty
placeholder that fails silently.

---

## 9. Session checklists

**Starting anywhere:**

1. Is there a `{project}_handoff.md`? Read the last entry first (`30_artifacts.md` §6).
2. `grep -r "@me:"` — an unanswered `@me:` is a user instruction, not a note.
3. In Cowork: confirm you have read `AGENTS.core.md` and say so.

**Ending with work unfinished:** append a handoff entry — State / Next step /
Blocked by / Do not. `State` is bound by N4.

**After any governance change:** run the §5 battery and paste the output.

---

## 10. Do not

- **Do not let Cowork write outside its inbox.** The rule this document exists for.
- **Do not accept "verified" from any tool** without the command and the output
  beside it (N4). Antigravity and Claude Code can both run the checks; Cowork cannot
  run anything, so from Cowork the word is an N4 violation by construction.
- **Do not edit an installed copy** — `~/.claude/rules/*`, the `GEMINI.md` managed
  block. Edit the repo, run `deploy_LLM_contract.py`.
- **Do not put governance or working files in `knowledge/`.** Retrieval only.
- **Do not write into `.agent/` or `config/`.** Tool state, load-bearing.
- **Do not delete a file to resolve a problem** (N3). Move it to quarantine and let
  the user delete it.
- **Do not build when asked a question.** Answer it, BLUF, then stop.

---

## 11. Open

- **The Cowork Project instruction is untested.** Whether Cowork reliably honours it
  is unverified — it needs one live session and a quote test on N11.
- **`.agent/workflows/` was modified by Cowork on 2026-09-04** — `convert.md`,
  `audit_artifacts.md`, `convert_export.py`, and a new `export_to_word.md`. Live
  tooling, unreviewed, left in place deliberately.
- **`ABBREVIATIONS.md` §3 contradicts its own §9** on export naming order. Governs
  anything named by hand. Unresolved.
- **`~/Documents/cowork_quarantine/`** holds 29 files pulled out of the workspace.
  Deletable once you are satisfied nothing is needed.

---

## 12. Revision history

| Version | Date | Tool | R## | Change |
|---|---|---|---|---|
| 01 | 2026-09-04 | claude-code | R6 | Created — three-tool workflow, contract-load matrix including the Cowork row, promotion protocol |
| 02 | 2026-10-06 | claude-code | R30 | **Corrected the false premise this spec was built on.** §1 claimed Claude Code was "the only tool with a shell" and therefore the only tool whose "verified" means anything. One Antigravity session issued 209 `run_command` calls including `git`, `python -c`, `npx`, PowerShell cmdlets and `gh repo create`. §1 now states N4 plainly — a claim needs its command and output beside it, whoever makes it — with the original wording quoted in a correction note rather than erased. §2's table corrected to "yes, full" for Antigravity's shell and git. §4's hand-off trigger, §5's framing and ownership line, and §10's "Do not accept verified" bullet all rewritten, since each derived from the same premise. Title no longer claims three tools; Codex added with a note that §2 does not characterise it, as it is not installed here. Points at `rules/60_multi-agent.md` as the operative workflow, leaving this spec as the reference for Cowork promotion, file locations and contract loading |
| 03 | 2026-11-01 | antigravity | R10 | Updated contract version references from `v7.7` to `v8.0` and updated §3 table to reflect 7 rule files + 9 skills deployed via `deploy_LLM_contract.py` |
