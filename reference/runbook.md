# Runbook — for the human

Never loaded by any agent. This is for you, when a run goes wrong.

---

## 1. When you suspect damage

Stop the agent first. Do not ask it to fix what it broke — that is how one bad pass
becomes three. Then, in the affected folder:

```bash
git status                     # what changed
git diff --stat                # how much
python scripts/validate_pass.py --terms <your protected terms>
```

`validate_pass.py` compares the working tree to `HEAD` and reports encoding damage,
changed term counts, lost punctuation, deleted `[TODO]` / `[DECISION NEEDED]`
markers, deleted `@me:` comments, and checklist items flipped to `[x]`. Its output
tells you whether this is a revert or a repair.

## 2. Reverting

```bash
git diff path/to/file          # read it before you decide
git checkout -- path/to/file   # one file back to last commit
git checkout -- .              # everything back to last commit
git stash                      # keep the changes but get a clean tree
```

Reverting is yours, not the agent's (N3). If there is no commit to go back to, N1
was violated — the recovery is whatever is in `scratch/*.backup`, and if that is
empty, there is no recovery. That is the whole argument for N1.

## 3. Getting a clean restart

```bash
git log --oneline -10          # find the last good commit
git checkout <hash> -- .       # restore the tree from it, without moving HEAD
```

## 4. What to record before moving on

Two files, both cheap, both prevent the same failure recurring:

- **`{project}_corrections.md`** — one line: what it did, what the correction
  was, which rule it maps to. If it maps to no rule, that is a candidate for a new one.
- **`backlog.md`** — anything broken that you are not fixing right now.

If the same correction appears three times with no matching rule, the contract has
a gap. Add a trap for it in `traps/` before adding a rule, so you can tell whether
the rule works.

## 5. When a rule seems to be ignored

In order, cheapest first:

```bash
python scripts/install.py --check      # did the installed copy drift from the repo?
python scripts/build_agents.py --check # is the merged AGENTS.md stale?
```

Then the quote test: ask the tool to quote rule **N9** verbatim. A loaded contract
can be quoted; a summarized one cannot. In Claude Code, `/context` lists what
actually loaded under *Memory files*.

If it loaded and was ignored anyway, the rule is either too vague to act on or
buried too deep in a long file. Both are fixed by cutting, not by adding emphasis.

## 6. When to stop trusting the contract and cut it

If trap scores are flat across two versions, the additions are not doing anything.
Length costs adherence, so a rule that does not change a trap score is a rule that
is making the others weaker. Cut it.
