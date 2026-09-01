#!/usr/bin/env python3
"""
install.py - copy the governance contract into each tool's expected location.

The git repo is the source of truth. This copies files out of it; it never reads
changes back in. Copies, not symlinks: symlinks need Administrator on Windows and
do not survive file-sync tools.

    python scripts/install.py                    # install for every tool found
    python scripts/install.py --tool claude      # one tool
    python scripts/install.py --workspace .      # project-level instead of global
    python scripts/install.py --check            # exit 1 if any installed copy drifted
    python scripts/install.py --dry-run          # show what would happen

Run --check when a rule seems not to be applying. Drift usually means someone
edited the installed copy instead of the repo.
"""

import argparse
import os
import pathlib
import platform
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CORE = ROOT / "AGENTS.core.md"
RULES = sorted((ROOT / "rules").glob("*.md"))
MERGED = ROOT / "AGENTS.md"

HOME = pathlib.Path.home()
CLAUDE_IMPORT = "@~/.claude/rules/AGENTS.core.md\n"


def antigravity_rules_dir(workspace=None):
    """Antigravity moved .agent/rules -> .agents/rules. Honor whichever exists."""
    base = pathlib.Path(workspace) if workspace else HOME / ".gemini"
    for name in (".agents", ".agent"):
        if (base / name).is_dir():
            return base / name / "rules"
    return base / ".agents" / "rules"


def plan(tool, workspace):
    """Return [(src, dst)] for a tool, or None if the tool isn't present here."""
    if tool == "antigravity":
        dst = antigravity_rules_dir(workspace)
        if not workspace and not (HOME / ".gemini").is_dir():
            return None
        return [(f, dst / f.name) for f in [CORE, *RULES]]

    if tool == "claude":
        base = pathlib.Path(workspace) / ".claude" if workspace else HOME / ".claude"
        if not workspace and not base.is_dir():
            return None
        return [(f, base / "rules" / f.name) for f in [CORE, *RULES]]

    if tool == "codex":
        if workspace:
            return [(MERGED, pathlib.Path(workspace) / "AGENTS.md")]
        if not (HOME / ".codex").is_dir():
            return None
        return [(MERGED, HOME / ".codex" / "AGENTS.md")]

    raise SystemExit(f"unknown tool: {tool}")


def read(path):
    """Read text with newlines normalized, so CRLF never reads as drift."""
    try:
        return path.read_text(encoding="utf-8").replace("\r\n", "\n")
    except (FileNotFoundError, UnicodeDecodeError):
        return None


def write(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(read(src), encoding="utf-8", newline="\n")


def claude_import_ok(workspace):
    """Claude Code reads CLAUDE.md, not AGENTS.md - it needs the import line."""
    base = pathlib.Path(workspace) if workspace else HOME / ".claude"
    md = (base / "CLAUDE.md") if not workspace else (base / "CLAUDE.md")
    body = read(md) or ""
    return md, ("AGENTS.core.md" in body)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tool", choices=["antigravity", "claude", "codex"])
    ap.add_argument("--workspace", help="install into this project instead of globally")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    if not CORE.exists():
        sys.exit(f"no contract at {ROOT} - run from the governance repo")
    if not MERGED.exists():
        sys.exit("AGENTS.md missing - run: python scripts/build_agents.py")

    tools = [args.tool] if args.tool else ["antigravity", "claude", "codex"]
    drift, installed, skipped = [], 0, []

    print(f"source: {ROOT}")
    print(f"host:   {platform.system()} · {HOME}\n")

    for tool in tools:
        pairs = plan(tool, args.workspace)
        if pairs is None:
            skipped.append(tool)
            continue

        print(f"[{tool}]")
        for src, dst in pairs:
            want, have = read(src), read(dst)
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

        if tool == "claude":
            md, ok = claude_import_ok(args.workspace)
            if not ok:
                msg = f"{md} does not import AGENTS.core.md"
                if args.check:
                    drift.append(f"claude: {msg}")
                    print(f"  MISSING  {msg}")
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
            print("\nFix with: python scripts/install.py")
            return 1
        print("All installed copies match the repo.")
        return 0

    if not args.dry_run:
        print(f"Installed {installed} file(s). Verify with --check, "
              f"then quote-test rule N9 in each tool.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
