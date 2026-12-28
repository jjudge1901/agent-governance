#!/usr/bin/env python3
"""
session_start.py - Antigravity SessionStart hook for agent-governance.

Reads workspacePaths/cwd JSON from stdin, detects whether the session opened
inside a project folder, and injects git status + Unified Project Board
(Status, 100% of Standing Decisions and Don't Repeat, active Milestones only)
plus automated Milestone and 5-commit _spec.md drift alerts. Falls back
gracefully to legacy *_handoff.md on untouched repos. Zero external deps.
"""

import json
import pathlib
import re
import subprocess
import sys

HOME = pathlib.Path.home()
MAX_ACTIVE_ENTRIES = 10
MAX_TASKS_LINES = 45
SPEC_DRIFT_COMMITS = 5
SUPERSEDED_RE = re.compile(r"\[SUPERSEDED\b", re.IGNORECASE)
PLACEHOLDER_BULLET_RE = re.compile(r"^-\s*\*\(")
SHA_RE = re.compile(r"^[0-9a-fA-F]{7,40}$")
CHECKBOX_RE = re.compile(r"^\s*[-*]\s*\[([ xX~])\]")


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


def normalize_prefix(project, root=None):
    """Normalize folder/project names (honoring optional validate_pass.json project_prefix)."""
    if root is not None:
        cfg_path = pathlib.Path(root) / "validate_pass.json"
        if cfg_path.is_file():
            try:
                data = json.loads(cfg_path.read_text(encoding="utf-8"))
                if isinstance(data, dict) and data.get("project_prefix"):
                    pref = str(data["project_prefix"]).strip().lower()
                    if re.fullmatch(r"[a-z0-9]+", pref):
                        return pref
            except (OSError, json.JSONDecodeError):
                pass
    if project == "agent-governance":
        return "governance"
    return re.sub(r"[^a-z0-9]", "", (project or "").lower())


def find_docs_with_matches(root, project, suffix):
    """Return (selected_path_or_none, all_matches) for docs/*_<suffix>."""
    docs = root / "docs"
    if not docs.is_dir():
        return None, []
    prefix = normalize_prefix(project, root=root)
    candidates = []
    for pref in (prefix, project):
        if pref and pref not in candidates:
            candidates.append(pref)
    matches = sorted(docs.glob(f"*_{suffix}"))
    for pref in candidates:
        candidate = docs / f"{pref}_{suffix}"
        if candidate.is_file():
            return candidate, matches
    if len(matches) == 1:
        return matches[0], matches
    if len(matches) > 1 and suffix == "tasks.md":
        return matches[0], matches
    return None, matches


def find_doc(root, project, suffix):
    """Locate docs/<project>_<suffix> or docs/<normalized_prefix>_<suffix>."""
    selected, _ = find_docs_with_matches(root, project, suffix)
    return selected


def check_continuity_fast(root, project):
    """Fast (<50 ms, zero subprocess) check of 2-file continuity singletons and legacy leftovers."""
    docs = root / "docs"
    prefix = normalize_prefix(project, root=root) or project.lower()
    existing_names = {p.name for p in docs.iterdir() if p.is_file()} if docs.is_dir() else set()
    issues = []
    missing = []
    for suffix in ("spec.md", "tasks.md"):
        expected = f"{prefix}_{suffix}"
        if expected not in existing_names:
            missing.append(f"docs/{expected}")
    if missing:
        issues.append(
            "Missing standard continuity file(s): "
            + ", ".join(missing)
            + " — run `/upgrade_project`."
        )
    if f"{prefix}_handoff.md" in existing_names:
        issues.append(
            f"Legacy `docs/{prefix}_handoff.md` present — migrate to Unified Project Board (`docs/{prefix}_tasks.md`) when ready via `/upgrade_project`."
        )
    if (root / "backlog.md").is_file():
        issues.append(f"Legacy root `backlog.md` present — run `/upgrade_project` to migrate into `docs/{prefix}_tasks.md`.")
    all_tasks = sorted(p for p in docs.glob("*_tasks.md") if p.is_file()) if docs.is_dir() else []
    if len(all_tasks) > 1:
        names = ", ".join(p.name for p in all_tasks)
        issues.append(
            f"Multiple `*_tasks.md` boards detected in `docs/` ({names}) — run `/upgrade_project` to consolidate into `docs/{prefix}_tasks.md`."
        )
    return issues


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


def parse_unified_board(path):
    """Parse a Unified Project Board (*_tasks.md). Returns dict or None if legacy format."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return None
    if "## Status" not in text and "## Standing Decisions" not in text and "## Milestones" not in text:
        return None

    lines = text.splitlines()
    status_lines = []
    decisions = []
    dont_repeat = []
    milestones = []  # [(title, lines, open_count, done_count)]
    section = None
    cur_milestone = None

    def flush_milestone():
        nonlocal cur_milestone
        if cur_milestone is not None:
            milestones.append(cur_milestone)
            cur_milestone = None

    for line in lines:
        stripped = line.strip()
        if stripped.startswith("## "):
            flush_milestone()
            low = stripped.lower()
            if low.startswith("## status"):
                section = "status"
            elif low.startswith("## standing decisions"):
                section = "decisions"
            elif low.startswith("## don't repeat") or low.startswith("## dont repeat"):
                section = "dont_repeat"
            elif low.startswith("## milestones"):
                section = "milestones"
            else:
                section = None
            continue

        if section == "status":
            if stripped:
                status_lines.append(line)
        elif section == "decisions" and stripped.startswith("- "):
            if not PLACEHOLDER_BULLET_RE.match(stripped) and not SUPERSEDED_RE.search(stripped):
                decisions.append(stripped)
        elif section == "dont_repeat" and stripped.startswith("- "):
            if not PLACEHOLDER_BULLET_RE.match(stripped):
                dont_repeat.append(stripped)
        elif section == "milestones":
            if stripped.startswith("### "):
                flush_milestone()
                cur_milestone = [stripped[4:].strip(), [line], 0, 0]
            elif cur_milestone is not None:
                if stripped:
                    cur_milestone[1].append(line)
                    m = CHECKBOX_RE.match(line)
                    if m:
                        if m.group(1).lower() == "x":
                            cur_milestone[3] += 1
                        else:
                            cur_milestone[2] += 1
            elif stripped.startswith("- ") and not PLACEHOLDER_BULLET_RE.match(stripped):
                cur_milestone = ["Active", [line], 0, 0]
                m = CHECKBOX_RE.match(line)
                if m:
                    if m.group(1).lower() == "x":
                        cur_milestone[3] += 1
                    else:
                        cur_milestone[2] += 1
    flush_milestone()

    active_blocks = []
    completed_titles = []
    for title, mlines, open_cnt, done_cnt in milestones:
        if done_cnt > 0 and open_cnt == 0:
            completed_titles.append(title)
        else:
            active_blocks.append("\n".join(mlines))

    return {
        "status": "\n".join(status_lines) if status_lines else None,
        "decisions": decisions,
        "dont_repeat": dont_repeat,
        "active_milestones": active_blocks,
        "completed_milestones": completed_titles,
    }


def check_spec_drift(root, spec_path, threshold=SPEC_DRIFT_COMMITS):
    """Return (commit_count, synced_sha) if HEAD is >= threshold commits past synced_sha, else None."""
    if not spec_path or not spec_path.is_file():
        return None
    try:
        text = spec_path.read_text(encoding="utf-8")
    except OSError:
        return None
    m_fm = re.match(r"\A---\r?\n(.*?)\r?\n---", text, re.S)
    if not m_fm:
        return None
    synced_sha = None
    for ln in m_fm.group(1).splitlines():
        if ":" in ln:
            k, v = ln.split(":", 1)
            if k.strip() == "synced_sha":
                val = v.strip().strip('"').strip("'")
                if SHA_RE.match(val):
                    synced_sha = val
                break
    if not synced_sha:
        return None
    try:
        proc = subprocess.run(
            ["git", "-C", str(root), "rev-list", "--count", f"{synced_sha}..HEAD"],
            capture_output=True,
            text=True,
            timeout=2,
        )
        if proc.returncode == 0 and proc.stdout.strip().isdigit():
            count = int(proc.stdout.strip())
            if count >= threshold:
                return count, synced_sha
    except Exception:
        return None
    return None


def build_message(payload):
    project, root = find_project_root(payload.get("workspacePaths"), payload.get("cwd"))
    if not root:
        return (
            "[SessionStart] No project folder detected in workspacePaths. "
            "Make zero file reads and ask via [DECISION NEEDED]: Quick/General Chat, "
            "Existing Project (<name>), or New Project (<name>) per rules/60_multi-agent.md §1."
        )

    status = git_status_summary(root)
    spec_path, _ = find_docs_with_matches(root, project, "spec.md")
    handoff_path, _ = find_docs_with_matches(root, project, "handoff.md")
    tasks_path, _ = find_docs_with_matches(root, project, "tasks.md")
    continuity_issues = check_continuity_fast(root, project)
    wt_tag = " [Worktree]" if (root / ".git").is_file() else ""

    parts = [
        f"[SessionStart] Active project detected: `{project}`{wt_tag} (`{root}`).",
        f"Turn-1 rule (60_multi-agent.md §1): Do NOT ask 'which project?'. Show `{project}` and ask "
        f"'Quick chat, or continue working in `{project}`?' (or enter directly if the user's message "
        f"already names the project or a slash command; stop via [DECISION NEEDED] if git is dirty or behind).",
        f"Git status (`git status --short -b`):\n{status}",
    ]

    if continuity_issues:
        parts.append("[Continuity Check]\n" + "\n".join(f"- {item}" for item in continuity_issues))

    unified = parse_unified_board(tasks_path) if tasks_path else None
    if unified is not None:
        if unified["status"]:
            parts.append(f"Status (`{tasks_path.name}`):\n{unified['status']}")
        if unified["decisions"]:
            parts.append(
                f"Standing Decisions ({len(unified['decisions'])}, all active):\n"
                + "\n".join(unified["decisions"])
            )
        if unified["dont_repeat"]:
            parts.append(
                f"Don't Repeat ({len(unified['dont_repeat'])}, all active):\n"
                + "\n".join(unified["dont_repeat"])
            )
        if unified["active_milestones"]:
            parts.append(
                f"Active Milestones (`{tasks_path.name}`):\n"
                + "\n\n".join(unified["active_milestones"])
            )
        if unified["completed_milestones"]:
            done_list = ", ".join(f"`{t}`" for t in unified["completed_milestones"])
            spec_label = f"`docs/{spec_path.name}`" if spec_path else "`docs/*_spec.md`"
            parts.append(
                f"[Milestone Complete — Full Spec Review] Milestone(s) {done_list} have all tickets checked `[x]`. "
                f"Prompt a full {spec_label} + `Don't Repeat` global-corrections review before starting the next milestone, "
                f"then move completed milestone(s) under `## Completed`."
            )
    else:
        # Legacy fallback for repos not yet migrated from *_handoff.md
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
            parts.append(f"No `docs/*_tasks.md` or `docs/*_handoff.md` found yet in `{project}`.")

        if tasks_path:
            tasks_summary = parse_tasks(tasks_path)
            if tasks_summary:
                parts.append(f"Active Ticket Board (`{tasks_path.name}`):\n{tasks_summary}")

    drift = check_spec_drift(root, spec_path)
    if drift:
        cnt, sha = drift
        parts.append(
            f"[Spec Review — Drift Check] {cnt} commits have shipped since `docs/{spec_path.name}` "
            f"was last synced (`synced_sha: {sha}`). Offer a 60-second plain-English spec update for user approval."
        )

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
