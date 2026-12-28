#!/usr/bin/env python3
"""
deploy_LLM_contract.py - put the governance contract where each tool actually reads it.

The git repo is the source of truth. This copies outward; it never reads changes
back in. Copies, not symlinks: symlinks need Administrator on Windows and do not
survive file-sync tools.

    python scripts/deploy_LLM_contract.py                    # install for every tool found
    python scripts/deploy_LLM_contract.py --tool claude      # one tool
    python scripts/deploy_LLM_contract.py --workspace .      # project-level instead of global
    python scripts/deploy_LLM_contract.py --check            # exit 1 if an installed copy drifted
    python scripts/deploy_LLM_contract.py --doctor           # report what this machine looks like
    python scripts/deploy_LLM_contract.py --dry-run          # show what would happen

Antigravity gets two things: (1) a local plugin bundle at
~/.gemini/config/plugins/agent-governance/ (plugin.json + one consolidated
trigger: always_on rules/AGENTS.md built from AGENTS.built.md, <= 24 KB, with
retired split rule files pruned) plus hooks, global ~/.gemini/scripts/validate_pass.py,
and all skills in ~/.gemini/config/skills/, and (2) a 1-line managed pointer
block inside ~/.gemini/GEMINI.md. Everything outside the markers is left as it was.

Expects: Python 3.8+ stdlib, AGENTS.core.md, AGENTS.built.md, rules/*.md, skills/*/SKILL.md, hooks/*, scripts/validate_pass.py.
Writes: installed copies under ~/.gemini/, ~/.claude/, and ~/.codex/ (nothing in --check, --doctor, or --dry-run modes).
"""

import argparse
import pathlib
import platform
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CORE = ROOT / "AGENTS.core.md"
RULES = sorted((ROOT / "rules").glob("*.md"))
SKILLS = sorted((ROOT / "skills").glob("*/SKILL.md"))
HOOKS_JSON = ROOT / "hooks" / "hooks.json"
HOOK_SCRIPTS = sorted((ROOT / "hooks").glob("*.py"))
VALIDATOR = ROOT / "scripts" / "validate_pass.py"
RETIRED_SKILLS = ("kickoff_eng_review", "deepen_project", "handoff")
RETIRED_HOOKS = ("compaction_guard.py",)
MERGED = ROOT / "AGENTS.built.md"
HOME = pathlib.Path.home()

GEMINI = HOME / ".gemini" / "GEMINI.md"
GLOBAL_SCRIPTS = HOME / ".gemini" / "scripts"
AG_PLUGIN = HOME / ".gemini" / "config" / "plugins" / "agent-governance"
AG_RULES = AG_PLUGIN / "rules"
AG_MANIFEST = (
    '{\n'
    '  "name": "agent-governance",\n'
    '  "displayName": "Agent Governance",\n'
    '  "version": "8.4.3",\n'
    '  "description": "Agent Operating Contract v8.4.3 rules preloaded globally across workspaces."\n'
    '}\n'
)
AG_RULE_HEADER = "---\ntrigger: always_on\n---\n\n"
FRONTMATTER = re.compile(r"\A---\n.*?\n---\n", re.S)
OPERATOR_ONLY = re.compile(r"\n?<!-- operator-only -->.*?<!-- /operator-only -->\n?", re.S)
BEGIN = "<!-- BEGIN agent-governance -->"
END = "<!-- END agent-governance -->"
STALE = re.compile(r"AGENTS_v[0-9.]+\.md|WORKSPACE_GUIDELINES\.md")

CLAUDE_IMPORT = "@~/.claude/rules/AGENTS.core.md\n"


def gemini_block():
    return (
        f"{BEGIN}\n"
        f"Agent Operating Contract v8.4.3 loads via plugin `agent-governance` (`{AG_RULES / 'AGENTS.md'}`).\n"
        f"{END}\n"
    )


def read(path):
    """Read text with newlines normalized, so CRLF never reads as drift."""
    try:
        return path.read_text(encoding="utf-8").replace("\r\n", "\n")
    except (FileNotFoundError, UnicodeDecodeError):
        return None


def ag_rule_text(path):
    """Prepend trigger: always_on frontmatter and strip operator-only blocks for Antigravity plugin rules."""
    text = read(path)
    if text is None:
        return None
    body = OPERATOR_ONLY.sub("\n", FRONTMATTER.sub("", text)).strip()
    return AG_RULE_HEADER + body + "\n"


def want_text(src):
    return src if isinstance(src, str) else read(src)


def write(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(want_text(src), encoding="utf-8", newline="\n")


def splice(existing, block):
    """Replace the managed block, preserving everything around it."""
    if existing is None:
        return block
    if BEGIN in existing and END in existing:
        head, rest = existing.split(BEGIN, 1)
        _, tail = rest.split(END, 1)
        return head + block.strip() + tail
    return existing.rstrip() + "\n\n" + block


def plan(tool, workspace):
    """[(src_or_str, dst)] for file-copy tools, or None if the tool isn't on this machine."""
    if tool == "antigravity":
        if workspace or not (HOME / ".gemini").is_dir():
            return None
        manifest = [(AG_MANIFEST, AG_PLUGIN / "plugin.json")]
        rules = [(ag_rule_text(MERGED), AG_RULES / "AGENTS.md")]
        hooks = []
        if HOOKS_JSON.is_file():
            hooks.append((HOOKS_JSON, AG_PLUGIN / "hooks.json"))
            hooks.extend((h, AG_PLUGIN / "hooks" / h.name) for h in HOOK_SCRIPTS)
        scripts = [(VALIDATOR, GLOBAL_SCRIPTS / "validate_pass.py")] if VALIDATOR.is_file() else []
        skills = [(s, HOME / ".gemini" / "config" / "skills" / s.parent.name / "SKILL.md")
                  for s in SKILLS]
        return manifest + rules + hooks + scripts + skills
    if tool == "claude":
        base = pathlib.Path(workspace) / ".claude" if workspace else HOME / ".claude"
        if not workspace and not base.is_dir():
            return None
        rules = [(f, base / "rules" / f.name) for f in [CORE, *RULES]]
        skills = [(s, base / "skills" / s.parent.name / "SKILL.md") for s in SKILLS]
        return rules + skills
    if tool == "codex":
        if workspace:
            return [(MERGED, pathlib.Path(workspace) / "AGENTS.md")]
        if not (HOME / ".codex").is_dir():
            return None
        return [(MERGED, HOME / ".codex" / "AGENTS.md")]
    raise SystemExit(f"unknown tool: {tool}")


def retired_files(tool, workspace):
    """Installed paths (retired skills, retired hooks, and split plugin rules) that should no longer exist."""
    if tool == "antigravity":
        if workspace or not (HOME / ".gemini").is_dir():
            return []
        old_skills = [HOME / ".gemini" / "config" / "skills" / name / "SKILL.md"
                      for name in RETIRED_SKILLS]
        old_hooks = [AG_PLUGIN / "hooks" / name for name in RETIRED_HOOKS]
        old_rules = (sorted(p for p in AG_RULES.glob("*.md") if p.name != "AGENTS.md")
                     if AG_RULES.is_dir() else [])
        return old_rules + old_hooks + old_skills
    if tool == "claude":
        base = pathlib.Path(workspace) / ".claude" if workspace else HOME / ".claude"
        if not workspace and not base.is_dir():
            return []
        return [base / "skills" / name / "SKILL.md" for name in RETIRED_SKILLS]
    return []


def remove_retired(dst):
    """Remove a retired file and its parent folder if it was a skill dir and is now empty."""
    dst.unlink()
    if dst.name == "SKILL.md":
        try:
            dst.parent.rmdir()
        except OSError:
            pass


def git(*args):
    try:
        r = subprocess.run(["git", "-C", str(ROOT), *args],
                           capture_output=True, text=True, timeout=10)
        return r.stdout.strip() if r.returncode == 0 else None
    except Exception:
        return None


def doctor():
    print(f"machine   {platform.system()} {platform.release()} · {platform.machine()}")
    print(f"python    {platform.python_version()}")
    print(f"home      {HOME}")
    print(f"repo      {ROOT}")
    print(f"branch    {git('rev-parse', '--abbrev-ref', 'HEAD') or '(not a git repo)'}")
    print(f"remote    {git('remote', 'get-url', 'origin') or '(none)'}")
    dirty = git("status", "--porcelain")
    print(f"tree      {'clean' if dirty == '' else 'UNCOMMITTED CHANGES' if dirty else '(unknown)'}")
    print(f"AGENTS.built.md {'present' if MERGED.exists() else 'MISSING - run build_agents.py'}")
    print()

    body = read(GEMINI)
    if body is None:
        print(f"[antigravity] {GEMINI} does not exist - install will create it")
    else:
        state = "managed block present" if BEGIN in body else "NO managed block - run install"
        print(f"[antigravity] {GEMINI} · {len(body)} chars · {state}")
        outside = body.split(BEGIN)[0] + body.split(END)[-1] if BEGIN in body else body
        for m in set(STALE.findall(outside)):
            print(f"              STALE reference to {m} - superseded, remove that line by hand")
    for legacy in (".agent", ".agents"):
        d = HOME / ".gemini" / legacy / "rules"
        if d.is_dir() and any(d.iterdir()):
            print(f"              {d} has files - Antigravity does not read this; safe to delete")
    ag_files = plan("antigravity", None) or []
    if ag_files:
        bad_ag = [d for s, d in ag_files if want_text(s) != read(d)]
        ret_ag = [d for d in retired_files("antigravity", None) if d.exists()]
        total_bad_ag = len(bad_ag) + len(ret_ag)
        print(f"              {len(ag_files)} file(s) (plugin + rules + hooks + scripts + skills) · "
              f"{'all match the repo' if not total_bad_ag else str(total_bad_ag) + ' MISSING, DRIFTED, or RETIRED'}")

    for tool in ("claude", "codex"):
        pairs = plan(tool, None)
        if pairs is None:
            print(f"[{tool}] not installed on this machine")
            continue
        bad = [d for s, d in pairs if want_text(s) != read(d)]
        ret = [d for d in retired_files(tool, None) if d.exists()]
        total_bad = len(bad) + len(ret)
        print(f"[{tool}] {len(pairs)} file(s) · "
              f"{'all match the repo' if not total_bad else str(total_bad) + ' MISSING, DRIFTED, or RETIRED'}")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tool", choices=["antigravity", "claude", "codex"])
    ap.add_argument("--workspace", help="install into this project instead of globally")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--doctor", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    if not CORE.exists():
        sys.exit(f"no contract at {ROOT} - run from the governance repo")
    if args.doctor:
        return doctor()
    if not MERGED.exists():
        sys.exit("AGENTS.built.md missing - run: python scripts/build_agents.py")

    tools = [args.tool] if args.tool else ["antigravity", "claude", "codex"]
    drift, installed, skipped = [], 0, []
    print(f"source: {ROOT}\nhost:   {platform.system()} · {HOME}\n")

    for tool in tools:
        # Antigravity: a managed block inside the single global rule file.
        if tool == "antigravity":
            if args.workspace:
                skipped.append("antigravity (global only)")
                continue
            if not (HOME / ".gemini").is_dir():
                skipped.append(tool)
                continue
            print("[antigravity]")
            body = read(GEMINI)
            want = splice(body, gemini_block())
            if args.check:
                state = "ok" if body == want else ("MISSING" if body is None else "DRIFTED")
                if state != "ok":
                    drift.append(f"antigravity: {GEMINI} {state}")
                print(f"  {state:8} {GEMINI}")
            elif args.dry_run:
                print(f"  would update managed block in {GEMINI}")
            else:
                GEMINI.parent.mkdir(parents=True, exist_ok=True)
                GEMINI.write_text(want, encoding="utf-8", newline="\n")
                installed += 1
                print(f"  wrote    {GEMINI} (managed block; rest preserved)")
            outside = (body or "").split(BEGIN)[0] + (body or "").split(END)[-1]
            for m in sorted(set(STALE.findall(outside))):
                print(f"  NOTE     GEMINI.md still references {m} - superseded, "
                      f"remove that line by hand")
            for src, dst in (plan("antigravity", None) or []):
                want_s, have_s = want_text(src), read(dst)
                if args.check:
                    state = "ok" if want_s == have_s else ("MISSING" if have_s is None else "DRIFTED")
                    if state != "ok":
                        drift.append(f"antigravity: {dst} {state}")
                    print(f"  {state:8} {dst}")
                elif args.dry_run:
                    print(f"  would copy -> {dst}")
                else:
                    write(src, dst)
                    installed += 1
                    print(f"  wrote    {dst}")
            for dst in retired_files("antigravity", None):
                if not dst.exists():
                    continue
                if args.check:
                    drift.append(f"antigravity: {dst} RETIRED")
                    print(f"  RETIRED  {dst}")
                elif args.dry_run:
                    print(f"  would remove retired {dst}")
                else:
                    remove_retired(dst)
                    print(f"  removed  {dst} (retired)")
            print()
            continue

        pairs = plan(tool, args.workspace)
        if pairs is None:
            skipped.append(tool)
            continue

        print(f"[{tool}]")
        for src, dst in pairs:
            want, have = want_text(src), read(dst)
            if args.check:
                state = "ok" if want == have else ("MISSING" if have is None else "DRIFTED")
                if state != "ok":
                    drift.append(f"{tool}: {dst} {state}")
                print(f"  {state:8} {dst}")
            elif args.dry_run:
                print(f"  would copy -> {dst}")
            else:
                write(src, dst)
                installed += 1
                print(f"  wrote    {dst}")
        for dst in retired_files(tool, args.workspace):
            if not dst.exists():
                continue
            if args.check:
                drift.append(f"{tool}: {dst} RETIRED")
                print(f"  RETIRED  {dst}")
            elif args.dry_run:
                print(f"  would remove retired {dst}")
            else:
                remove_retired(dst)
                print(f"  removed  {dst} (retired)")

        if tool == "claude":
            md = (pathlib.Path(args.workspace) if args.workspace else HOME / ".claude") / "CLAUDE.md"
            if "AGENTS.core.md" not in (read(md) or ""):
                if args.check:
                    drift.append(f"claude: {md} does not import AGENTS.core.md")
                    print(f"  MISSING  {md} does not import AGENTS.core.md")
                elif not args.dry_run:
                    md.parent.mkdir(parents=True, exist_ok=True)
                    with md.open("a", encoding="utf-8", newline="\n") as fh:
                        fh.write(("\n" if read(md) else "") + CLAUDE_IMPORT)
                    print(f"  wrote    {md} (added import)")
            else:
                print(f"  ok       {md} imports the core")
        print()

    if skipped:
        print(f"not installed on this machine: {', '.join(skipped)}\n")

    if args.check:
        if drift:
            print(f"{len(drift)} problem(s):")
            for d in drift:
                print(f"  {d}")
            print("\nFix with: python scripts/deploy_LLM_contract.py")
            return 1
        print("All installed copies match the repo.")
        return 0

    if not args.dry_run:
        print(f"Installed {installed} target(s). Verify with --check, "
              f"then quote-test rule N11 in each tool.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
