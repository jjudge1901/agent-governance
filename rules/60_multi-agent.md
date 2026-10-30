# Multi-Agent and Multi-Machine Rules

Agent Operating Contract v7.8. Loads always — more than one tool, or more than one
machine, is the normal case here. Assumes `AGENTS.core.md`.

**Antigravity**, **Claude Code** and **Cowork** cannot see each other's screens or
history. The only shared thing is the file system. The first two run locally and
share folders, so nothing needs transferring; Cowork runs in the cloud and shares
nothing.

The reasoning, the evidence and the rejected alternatives are in
`docs/governance_multi-agent-workflow_plan.md`. This file is the operative part.

---

## 1. Where work lives (REQUIRED)

Project work goes in `projects/<name>/`. Never in a tool's session folder, never
loose in the workspace root.

A session folder is scoped to one conversation: invisible to every other tool and
every later session. Each project's `docs/<project>_artifacts_index.md` is the
register of what exists — read it rather than asking where something is.

## 2. Commit before switching tools (REQUIRED)

Not to transfer anything; both local tools already see the same files. Committing
creates a **before** picture. Without one, the next tool sees a file but cannot tell
what just changed in it, and can only guess rather than review.

## 3. Review means report, not edit (REQUIRED)

Asked to review, validate, or check something you do not own: report findings in
chat. Do not edit the file, do not append `[TODO]` or `[DECISION NEEDED]` to it, do
not "fix while you are in there." A review that silently edits hands the user an
opinion and a rewrite tangled together.

Replies to an existing `@me:` comment are the exception — `20_documents.md` §5
governs those, and `@agent` replies are additions, never edits to the user's text.

## 4. Whoever started a file keeps editing it (REQUIRED)

A default, not a fence, so routing is not re-decided every time. The user overrides
it by saying so. It divides work by a fact — who created the file — not by tool
strength, which is not a real distinction: Antigravity and Claude Code both have a
full shell, git and subagents.

## 5. Cowork writes only to its inbox (REQUIRED)

Cowork has no shell, no git, and cannot delete. It cannot run a command, so it cannot
verify anything — only claim it (N4). It writes to `~/Documents/cowork_inbox/drafts/`
and nowhere else on the machine.

**Nothing Cowork produces is authoritative until a tool that can run commands has
checked it.** Promotion protocol: `docs/governance_tool-workflow_spec.md` §7.

## 5a. A rule change is not live until it is deployed (REQUIRED)

Editing a rule in the repo changes nothing for any tool. Run `build_agents.py`, then
`deploy_LLM_contract.py`, then `deploy_LLM_contract.py --check` — it must report all
copies match before the change counts as applied.

## 6. One task per session (REQUIRED)

A long conversation fills up and the tool summarises its own history to make room.
**The contract does not survive that summary.** An agent that has been truncated is
running on a remembered paraphrase of these rules, not the rules.

After any truncation or summarisation, re-read `AGENTS.core.md` before the next edit.

## 7. Write a handoff whenever you stop (REQUIRED)

The format is `30_artifacts.md` §6 — State / Next step / Blocked by / Do not. Write
one before: ending a session with work unfinished; switching tools mid-task; leaving
one machine for another; any pause longer than a short break.

A handoff says where the work stands. A `[DECISION NEEDED]` flag says what is waiting
on the user (`AGENTS.core.md` §2, N5). Both are needed; neither replaces the other.

## 8. Two machines: commit, push, pull (REQUIRED)

Chat history does not travel. Session folders do not travel. **Only what has been
committed *and* pushed crosses machines.**

- Leaving a machine: commit, write the handoff, push.
- Arriving at a machine: pull, read the handoff, then work.
- A new machine needs the contract once: clone `agent-governance`, run
  `python scripts/deploy_LLM_contract.py`.

A project travels only if it is a git repository **with a remote**. A repo with no
remote is as unreachable as no repo at all.

No branches and no pull requests for this work. Branching exists so several people
can change the same thing at once and merge later; one person working one place at a
time has nothing to merge.

---

<!-- operator-only -->
## 9. For the operator — what to say

These are for the user, not the agent. They are here so one page covers both sides
in the installed copies. `build_agents.py` strips this section from the generated
`AGENTS.md`, which only a tool ever reads.

**Start on an existing project.** The link between a conversation and a project is
the first sentence, not a setting:

```
Work on the project at C:\Users\<user>\.gemini\projects\<name>\.
Read its docs/<name>_artifacts_index.md and the last entry of its handoff
before anything else.
```

**Start a new project:**

```
Create a new project called <name> under ~/.gemini/projects/,
following 40_workspace.md §1.
```

Correct result — this and nothing more:

```
projects/<name>/
├── .git/          created and committed BEFORE any other write (N1)
├── backlog.md
└── docs/
```

Then give it a remote, or it exists on one machine only:

```
gh repo create <name> --private --source=. --remote=origin --push
```

**Start a fresh session** when the task changes, when a tool asks something it was
already told, or when it stops doing something it was doing earlier — all three mean
its context was truncated and it is working from a paraphrase of the rules.

**After changing a rule:** *"Rebuild and deploy, then show me the --check output."*
Nothing you edit in the repo reaches any tool until that runs.

**End a session:** *"Commit what we did, write a handoff entry, then push."*

**Switch tools mid-task:** *"Commit before I switch over."*

**Self-check, four questions:**

1. Does this project have a `.git/` folder and a remote?
2. Did the last session end with a commit and a handoff?
3. Is the work in `projects/<name>/` rather than a chat-session folder?
4. Did I push before leaving this machine?

**Catchable by eye:** if a tool writes any file before running `git init`, stop it.
N1 puts the repository first because a file written before the first commit has no
version to go back to.
<!-- /operator-only -->
