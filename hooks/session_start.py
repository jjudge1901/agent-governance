#!/usr/bin/env python3
"""
session_start.py - Antigravity SessionStart hook for agent-governance.

Reads workspacePaths/cwd JSON from stdin, detects whether the session opened
inside a project folder, and injects git status + Current State + active
*_tasks.md tickets + the last 10 active (non-[SUPERSEDED]) Locked Decisions
and Corrections via injectSteps. Zero external dependencies (Python stdlib).
"""

import json
import pathlib
import re
import subprocess
import sys

HOME = pathlib.Path.home()
MAX_ACTIVE_ENTRIES = 10
MAX_TASKS_LINES = 45
SUPERSEDED_RE = re.compile(r"\[SUPERSEDED\b", re.IGNORECASE)


def find_project_root(workspace_paths, cwd):
    """Return (project_name, root_path) if inside a project repo, else (None, None)."""
    candidates = [pathlib.Path(p) for p in (workspace_paths or []) if p]
    if cwd:
        candidates.append(pathlib.Path(cwd))

    gemini_root = (HOME / ".gemini").resolve()
    for raw in candidates:
        try:
            path = raw.resolve()
        except OSError:
            continue
        if path == gemini_root or path == HOME.resolve():
            continue
        if not path.exists():
            continue
        cur = path if path.is_dir() else path.parent
        # Walk up to find a .git marker (stop before ~/.gemini or filesystem root)
        while cur != cur.parent and cur != gemini_root and cur != HOME.resolve():
            if (cur / ".git").exists():
                return infer_project_name(cur), cur
            cur = cur.parent
    return None, None


def infer_project_name(root):
    """Derive a clean human project name (handles git worktrees under worktrees/<name>/<branch>)."""
    parts = root.parts
    for idx, part in enumerate(parts):
        if part.lower() == "worktrees" and idx + 1 < len(parts):
            return parts[idx + 1]
    return root.name


def find_doc(root, project, suffix):
    """Locate docs/<project>_<suffix> (or docs/governance_<suffix> for agent-governance)."""
    docs = root / "docs"
    if not docs.is_dir():
        return None
    prefixes = [project]
    if project == "agent-governance":
        prefixes.append("governance")
    for pref in prefixes:
        candidate = docs / f"{pref}_{suffix}"
        if candidate.is_file():
            return candidate
    matches = sorted(docs.glob(f"*_{suffix}"))
    return matches[0] if len(matches) == 1 else None


def git_status_summary(root):
    """Run git status --short -b with a short timeout; never raise."""
    try:
        proc = subprocess.run(
            ["git", "-C", str(root), "status", "--short", "-b"],
            capture_output=True,
            text=True,
            timeout=3,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            return proc.stdout.strip()
        return "(git status unavailable)"
    except Exception:
        return "(git status unavailable)"


def parse_handoff(path):
    """Extract Current State and the last 10 active (non-[SUPERSEDED]) Decisions & Corrections."""
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return None, [], []

    current_state = []
    decisions = []
    corrections = []
    section = None

    for line in lines:
        stripped = line.strip()
        if stripped.startswith("## Current State"):
            section = "state"
            current_state.append(line)
            continue
        if stripped.startswith("## Locked Decisions"):
            section = "decisions"
            continue
        if stripped.startswith("## Corrections"):
            section = "corrections"
            continue
        if stripped.startswith("## "):
            section = None
            continue

        if section == "state":
            if stripped:
                current_state.append(line)
        elif section == "decisions" and stripped.startswith("- "):
            if not SUPERSEDED_RE.search(stripped):
                decisions.append(stripped)
        elif section == "corrections" and stripped.startswith("- "):
            if not SUPERSEDED_RE.search(stripped):
                corrections.append(stripped)

    return (
        "\n".join(current_state) if current_state else None,
        decisions[-MAX_ACTIVE_ENTRIES:],
        corrections[-MAX_ACTIVE_ENTRIES:],
    )


def parse_tasks(path):
    """Extract compact active ticket board summary (open tickets + Next up, capped)."""
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return None

    # Strip YAML frontmatter if present
    start = 0
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                start = i + 1
                break

    kept = []
    for line in lines[start:]:
        if len(kept) >= MAX_TASKS_LINES:
            kept.append("... (read full *_tasks.md for remaining rows)")
            break
        kept.append(line)
    text = "\n".join(kept).strip()
    return text or None


def build_message(payload):
    project, root = find_project_root(payload.get("workspacePaths"), payload.get("cwd"))
    if not root:
        return (
            "[SessionStart] No project folder detected in workspacePaths. "
            "Make zero file reads and ask via [DECISION NEEDED]: Quick/General Chat, "
            "Existing Project (<name>), or New Project (<name>) per rules/60_multi-agent.md §1."
        )

    status = git_status_summary(root)
    handoff_path = find_doc(root, project, "handoff.md")
    tasks_path = find_doc(root, project, "tasks.md")

    parts = [
        f"[SessionStart] Active project detected: `{project}` (`{root}`).",
        f"Turn-1 rule (60_multi-agent.md §1): Do NOT ask 'which project?'. Show `{project}` and ask "
        f"'Quick chat, or continue working in `{project}`?' (or enter directly if the user's message "
        f"already names the project or a slash command; stop via [DECISION NEEDED] if git is dirty or behind).",
        f"Git status (`git status --short -b`):\n{status}",
    ]

    if handoff_path:
        state, decisions, corrections = parse_handoff(handoff_path)
        if state:
            parts.append(f"From `{handoff_path.name}`:\n{state}")
        if decisions:
            parts.append(
                f"Active Locked Decisions (last {len(decisions)}, excluding [SUPERSEDED]):\n"
                + "\n".join(decisions)
            )
        if corrections:
            parts.append(
                f"Active Corrections (last {len(corrections)}, excluding [SUPERSEDED]):\n"
                + "\n".join(corrections)
            )
    else:
        parts.append(f"No `docs/*_handoff.md` found yet in `{project}`.")

    if tasks_path:
        tasks_summary = parse_tasks(tasks_path)
        if tasks_summary:
            parts.append(f"Active Ticket Board (`{tasks_path.name}`):\n{tasks_summary}")

    return "\n\n".join(parts)


def main():
    raw = sys.stdin.read().strip()
    try:
        payload = json.loads(raw) if raw else {}
    except json.JSONDecodeError:
        payload = {}

    msg = build_message(payload)
    out = {"injectSteps": [{"systemMessage": {"systemMessage": msg}}]}
    sys.stdout.write(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
