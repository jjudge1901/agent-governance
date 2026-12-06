---
project: governance
topic:   skill-toolkit
type:    handoff
status:  superseded
version: "02"
created: 2026-10-22
updated: 2026-11-01
tool:    antigravity
r_id:    R10
---

# Skill Toolkit — Handoff

**Read this first if you are picking up the skills in `skills/`.** What exists, why it is shaped this way, and what is left.

---

## What the toolkit is

Six skills, one source in this repo, installed into both tools on this machine.

| Skill | Job | Changes files? |
|---|---|---|
| `audit_code` | Read-only audit of an existing project through a lens (`general`, `crash`, `perf`, `structure`, `security`, `all`); writes a ranked report with `file:line` evidence | Report only |
| `fix_code` | One problem per run, reproduced by a test, smallest fix, own commit; `all` works through an audit report without pausing except on high-risk items | Yes — commits, never pushes |
| `kickoff_eng_review` | Designs a new project before any code; independent critic via `steel_and_straw_men` | Design doc only |
| `ambition_upgrade` | Picks one or two of altitude, depth, range, speed; writes one improved request; lists skipped upgrades with "add X" | No |
| `deepen_project` | Depth only — the prompt from Felix Rieseberg's article, refined | No |
| `steel_and_straw_men` | The user's adversarial review; brought into the repo at R8 | No |

**Origins.** Eleven Instagram engineering prompts were reduced to the first three (the build-from-scratch ones became `kickoff_eng_review`). The depth prompt came from a video summarising Felix Rieseberg's *How to be more ambitious* (felixrieseberg.com, 2026-10-13); `ambition_upgrade` covers all four of his ambition types.

**Install locations** — same `<name>/SKILL.md` layout in both:
- Claude Code: `~/.claude/skills/`
- Antigravity (global): `~/.gemini/config/skills/`

Antigravity has deprecated workflows in favour of skills; its old `.agent/workflows/` copies are still in place.

---

## Decisions and why

| Decision | Why |
|---|---|
| Analysis and code changes are separate skills | One pass that analyses and rewrites produces a diff nobody can review |
| Every finding cites `file:line`; every fix is proven by a test | "Preserve functionality" is unverifiable otherwise (N4) |
| Subagents for critics and verifiers, never a second writer | A role played in the same context agrees with itself; two writers collide (N9) |
| `fix_code all` pauses only on high-risk items | Per-fix tests and commits are the safety; the user found one-at-a-time too slow |
| Upgrade skills never report results, only name checks | A real `/deepen_project` run stated "24/24 passing" it never ran |
| `ambition_upgrade` picks one or two upgrades, lists the rest | All four at once is long and the goals conflict; skipped ones stay recoverable |
| Speed also fires when facts are kept by hand in two places | Test 1 skipped Speed as "one-off" when its preview was the real fix |
| Lowercase folder names | Matches what the user types in Antigravity; Antigravity skills require lowercase |

---

## Head-to-head: `deepen_project` vs `ambition_upgrade`

| Test | Request | Result |
|---|---|---|
| 1 | Rebuild the `project-f` SIMPL program from scratch? | **Ambition.** Tighter rewrite that tested the request's belief instead of assuming the rebuild; Deepen's output contained stray garbage text. Ambition wrongly skipped Speed — fixed at `968972b` |
| 2 | Switchboard project goals | Not run |

Retire `deepen_project` only if Ambition wins test 2 as well.

---

## R9 — 2026-10-22 18:26 — claude-code

State:      Six skills in `skills/<name>/SKILL.md`, committed and pushed (`73fd9f1`), installed in `~/.claude/skills/` and `~/.gemini/config/skills/` — `diff -r` against the repo showed no differences at R8. Neither tool has been restarted to confirm the skills load. Old `.agent/workflows/` copies untouched.
Next step:  Restart Claude Code and Antigravity; confirm `/audit_code` appears in each `/` menu.
Blocked by: none. Twelve follow-ups recorded in `backlog.md` under "Skill toolkit — circle back (2026-10-22)".
Do not:     Click Antigravity's "Migrate with Agent" — it would turn the stale `.agent/workflows/` copies into skills and skip the current ones. Do not commit `scripts/export_to_word.py` — deliberately untracked; a better version sits in `git stash`.

---

## Revision history

| Version | Date | Tool | R## | Change |
|---|---|---|---|---|
| 01 | 2026-10-22 | claude-code | R9 | Created — skill toolkit state, decisions, head-to-head test 1, session handoff |
| 02 | 2026-11-01 | antigravity | R10 | Marked `status: superseded` — replaced as live project handoff by `docs/governance_handoff.md` in Contract v8.0 |
