# Multi-Agent and Multi-Machine Rules

Agent Operating Contract v8.0. Loads always — more than one tool, or more than one
machine, is the normal case here. Assumes `AGENTS.core.md`.

**Antigravity**, **Claude Code** and **Cowork** share only the file system (the first
two run locally; Cowork runs in the cloud and shares nothing). Reasoning and rejected
alternatives: `docs/governance_multi-agent-workflow_plan.md`.

---

## 1. Where work lives and Turn-1 intake (REQUIRED)

Project work goes in `projects/<name>/`, never in a session folder or workspace root
(`agent-governance` is the rule library, never the default project).

- **Turn-1 (`R1`) Intake Gate:** Unless `R1` names a project or slash command, make
  **zero file reads** and ask via `[DECISION NEEDED]` (core §2): **A) Quick/General
  Chat** (answer directly; no repo writes, handoff reads, or `R##` table),
  **B) Existing Project (`<name>`)** (run `/create_project <name>` if scaffold is
  missing, then read `docs/<name>_handoff.md` and `docs/<name>_artifacts_index.md` —
  `governance_*` here), or **C) New Project (`<name>`)** (run `/create_project <name>`
  to create `.git/` and the 5 folders).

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

A default, not a fence — the user overrides it by saying so. It divides work by who
created the file — not by tool capability (Antigravity and Claude Code both have shell,
git, and subagents). Shared continuity files (`docs/<project>_handoff.md`,
`docs/<project>_artifacts_index.md`, `backlog.md`) are updated by whichever tool is active.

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

Long conversations summarise their own history; **the contract and design rationale do
not survive that summary.** After truncation or summarisation, re-read `AGENTS.core.md`
and `docs/<project>_handoff.md` before the next edit.

## 7. Maintain `docs/<project>_handoff.md` across runs and tools (REQUIRED)

Format: `30_artifacts.md` §5 (`Current State` — `Goal / State / Files / Next step /
Blocked by / Do not` + 1-line `Locked Decisions` and `Corrections` appends). Run `/handoff`
before ending a session, hitting a 3-strike blocker (`10_execution.md` §3), switching
tools, or leaving a machine. A handoff records where work stands; `[DECISION NEEDED]`
flags what awaits the user (`AGENTS.core.md` §2, N5).

## 8. Two machines: commit, push, pull (REQUIRED)

Chat history does not travel. Session folders do not travel. **Only what has been
committed *and* pushed crosses machines.**

- Leaving a machine: commit, write the handoff, push.
- Arriving at a machine: pull, read the handoff, then work.
- A new machine needs the contract and skills once: clone `agent-governance`, run
  `python scripts/deploy_LLM_contract.py`.

A project travels only as a git repo **with a remote**. No branches or pull requests
(one operator working one place at a time has nothing to merge).

---

<!-- operator-only -->
## 9. For the operator — what to say

These are for the user, not the agent. They are here so one page covers both sides
in the installed copies. `build_agents.py` strips this section from the generated
`AGENTS.md`, which only a tool ever reads.

**Start on an existing project.** Unprompted chats open with the Turn-1 Intake Gate
(§1); to jump straight into a project on Turn 1, name it in your first sentence:

```
Work on the project at C:\Users\<user>\.gemini\projects\<name>\.
If the project folder or required scaffold is missing, launch /create_project <name> first;
otherwise read docs/<name>_handoff.md and docs/<name>_artifacts_index.md (governance_* in agent-governance) before anything else.
```

**Start a new project:**

```
Run /create_project <name> to scaffold C:\Users\<user>\.gemini\projects\<name>\
following 40_workspace.md §1.
```

Correct result — this and nothing more:

```
projects/<name>/
├── .git/          created and committed BEFORE any other write (N1)
├── .gitignore
├── backlog.md
├── docs/          (<name>_artifacts_index.md, <name>_handoff.md)
├── scripts/       (<name>_scripts_index.md)
└── scratch/, data/, src/ (.gitkeep)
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
