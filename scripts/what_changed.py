#!/usr/bin/env python3
"""
what_changed.py - one report of what moved across the workspace, and whether it
is safe to walk away from.

Answers the question git cannot answer on its own: not "what changed in this
repo" but "what changed anywhere, which tool did it, and what have I not pushed".
Folders that are not git repositories are reported too - those are the ones with
no history, where a change is invisible to every other check in this project.

    python scripts/what_changed.py                 # last 24 hours
    python scripts/what_changed.py --days 7        # a week
    python scripts/what_changed.py --all           # every project, quiet ones too
    python scripts/what_changed.py --root PATH     # a workspace other than the default
    python scripts/what_changed.py --watch PATH    # add a folder outside the workspace

Expects: python 3.7+, and git on PATH for repository detail. Without git it still
reports file activity and says so rather than guessing.

Writes: nothing. Read-only by design - it is a status report, not a fixer (X4).

Cross-platform notes, all load-bearing:
  - paths come from pathlib.Path.home(), never a literal home directory
  - stdout is forced to UTF-8; a Windows console defaults to cp1252 and would
    raise UnicodeEncodeError part-way through a report that quotes a commit
    subject containing an em dash
  - git runs as an argument list, never through a shell, so spaces in paths are
    safe on every platform
  - output is ASCII only, so it survives a redirect into a file with any locale

Created by R28, 2026-10-06.
"""

import argparse
import datetime as dt
import pathlib
import subprocess
import sys

try:  # a Windows console is cp1252; a quoted commit subject will break it
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
except (AttributeError, OSError):
    pass

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", ".idea",
             ".vscode", ".system_generated", ".tempmediaStorage"}


def git(repo, *args):
    """Run git in repo. Returns stdout as text, or None if git failed or is absent."""
    try:
        r = subprocess.run(["git", "-C", str(repo), *args],
                           capture_output=True, timeout=30)
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return None
    if r.returncode != 0:
        return None
    return r.stdout.decode("utf-8", errors="replace").strip()


def git_available():
    try:
        return subprocess.run(["git", "--version"], capture_output=True).returncode == 0
    except FileNotFoundError:
        return False


def recent_files(folder, cutoff):
    """Files modified since cutoff. Used for folders git cannot speak for."""
    hits = []
    for p in folder.rglob("*"):
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        try:
            if p.is_file() and p.stat().st_mtime >= cutoff:
                hits.append(p)
        except OSError:          # unreadable, vanished mid-walk, or a bad symlink
            continue
    return hits


def which_tool(repo, sha):
    """Which tool made a commit. Inferred, never certain - say so in the output."""
    body = git(repo, "show", "-s", "--format=%b", sha) or ""
    if "Co-Authored-By: Claude" in body:
        return "claude-code"
    return "unknown"


def ago(stamp):
    delta = dt.datetime.now(dt.timezone.utc) - stamp
    mins = int(delta.total_seconds() // 60)
    if mins < 60:
        return f"{mins}m ago"
    if mins < 60 * 24:
        return f"{mins // 60}h ago"
    return f"{mins // 1440}d ago"


def survey(folder, cutoff, have_git):
    """One folder's state. Never raises - an unreadable folder is a finding."""
    out = {"name": folder.name, "repo": False, "quiet": True, "notes": []}

    if have_git and (folder / ".git").exists():
        out["repo"] = True
        porcelain = git(folder, "status", "--porcelain") or ""
        lines = [l for l in porcelain.splitlines() if l.strip()]
        out["modified"] = len([l for l in lines if not l.startswith("??")])
        out["untracked"] = len([l for l in lines if l.startswith("??")])

        upstream = git(folder, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}")
        if upstream:
            ahead = git(folder, "rev-list", "--count", f"{upstream}..HEAD")
            out["unpushed"] = int(ahead) if ahead and ahead.isdigit() else 0
        else:
            out["unpushed"] = None
            out["notes"].append("no remote - cannot reach another machine")

        iso = git(folder, "log", "-1", "--format=%cI")
        if iso:
            when = dt.datetime.fromisoformat(iso)
            sha = git(folder, "log", "-1", "--format=%h") or "?"
            subject = (git(folder, "log", "-1", "--format=%s") or "")[:46]
            out["last"] = (when, sha, subject, which_tool(folder, sha))
            out["quiet"] = (when.timestamp() < cutoff and not lines
                            and not out["unpushed"])
        else:
            out["last"] = None
            out["notes"].append("repo with no commits")
            out["quiet"] = False
    else:
        hits = recent_files(folder, cutoff)
        out["recent"] = len(hits)
        out["quiet"] = not hits
        if have_git:
            out["notes"].append("NOT A GIT REPO - no history, cannot reach another machine")
        else:
            out["notes"].append("git unavailable - file times only")
    return out


def main():
    ap = argparse.ArgumentParser(description="What changed across the workspace.")
    ap.add_argument("--days", type=float, default=1, help="window in days (default 1)")
    ap.add_argument("--all", action="store_true", help="include folders with nothing to report")
    ap.add_argument("--root", help="workspace root (default: the parent of this repo)")
    ap.add_argument("--watch", action="append", default=[],
                    help="extra folder to include; repeatable")
    args = ap.parse_args()

    here = pathlib.Path(__file__).resolve().parent.parent
    root = pathlib.Path(args.root).expanduser() if args.root else here.parent
    cutoff = (dt.datetime.now() - dt.timedelta(days=args.days)).timestamp()
    have_git = git_available()

    if not root.is_dir():
        print(f"ERROR: workspace root does not exist: {root}", file=sys.stderr)
        print("Pass --root with the folder that holds your projects.", file=sys.stderr)
        return 2
    targets = sorted(p for p in root.iterdir() if p.is_dir())
    for extra in args.watch:
        p = pathlib.Path(extra).expanduser()
        if p.is_dir():
            targets.append(p)
        else:
            print(f"WARNING: --watch path is not a folder, skipped: {p}", file=sys.stderr)
    inbox = pathlib.Path.home() / "Documents" / "cowork_inbox"
    if inbox.is_dir() and inbox not in targets:
        targets.append(inbox)

    window = f"{args.days:g} day" + ("" if args.days == 1 else "s")
    print(f"what changed in the last {window} - {dt.datetime.now():%Y-%m-%d %H:%M}")
    print(f"watching {root}" + (f" (+{len(args.watch)} extra)" if args.watch else ""))
    if not have_git:
        print("WARNING: git not found on PATH - repository detail unavailable")
    print()

    rows = [survey(t, cutoff, have_git) for t in targets]
    shown = [r for r in rows if args.all or not r["quiet"]]

    if not shown:
        print(f"Nothing changed in {len(rows)} folder(s). Use --all to list them anyway.")
        return 0

    for r in shown:
        bits = []
        if r["repo"]:
            if r["modified"]:
                bits.append(f"{r['modified']} modified")
            if r["untracked"]:
                bits.append(f"{r['untracked']} untracked")
            if r["unpushed"]:
                bits.append(f"{r['unpushed']} UNPUSHED")
            if not bits:
                bits.append("clean")
        else:
            bits.append(f"{r['recent']} file(s) touched")

        print(f"  {r['name']:<30} {', '.join(bits)}")
        if r["repo"] and r.get("last"):
            when, sha, subject, tool = r["last"]
            print(f"  {'':<30} last commit {ago(when):>8}  {sha}  {subject}  [{tool}]")
        for note in r["notes"]:
            print(f"  {'':<30} {note}")

    print()
    unpushed = sum(r.get("unpushed") or 0 for r in rows)
    dirty = sum(1 for r in rows if r["repo"] and (r.get("modified") or r.get("untracked")))
    norepo = sum(1 for r in rows if not r["repo"])
    print(f"{len(rows)} folder(s): {dirty} with uncommitted changes, "
          f"{unpushed} unpushed commit(s), {norepo} not under git.")
    if unpushed:
        print("Unpushed work does not exist on any other machine (60_multi-agent.md rule 8).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
