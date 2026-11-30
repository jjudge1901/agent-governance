#!/usr/bin/env python3
"""
validate_pass.py - post-run check for agent edits.

Compares the working tree against git HEAD and fails on the damage patterns
that agents actually produce (encoding, mojibake, prose punctuation loss,
dropped flags/@me: comments, unverified [x] flips, handoff schema, and
docs/mockups/{project}_{topic}_mockup.<html|svg|png> validation; updated R1).
Run after every pass; paste the output.

    python validate_pass.py                 # all tracked files changed vs HEAD
    python validate_pass.py docs/roles.md   # specific files
    python validate_pass.py --terms Asana,Antigravity,Codex

Exit 0 = clean, 1 = at least one FAIL. Config file (optional):
    validate_pass.json  ->  {"protected_terms": ["Asana", "Switchboard"]}
"""

import json
import pathlib
import re
import subprocess
import sys

MOJIBAKE = ["â€™", "â€œ", "â€\x9d", "â€“", "â€”", "Ã©", "Ã¨", "Ã¡", "Ã­", "Ãº",
            "Â ", "Â·", "Â«", "ï¿½", "�", "ð\x9f"]
PUNCT = {"em dash": "—", "en dash": "–", "curly apos": "’",
         "curly quote": "“", "question mark": "?"}
MARKERS = ["[TODO]", "[DECISION NEEDED]", "[OPEN QUESTION]", "[ASSUMPTION]"]
TRUNCATED = re.compile("â€(?![™œ\x9d–—])")
CLAIMS = re.compile(r"\b(verified|tested|confirmed|validated)\b", re.I)
# Files that legitimately discuss the claim words instead of making claims.
NO_CLAIM_LINT = ["AGENTS.md", "AGENTS.built.md", "AGENTS.core.md",
                 "*/rules/*.md", "rules/*.md",
                 "*/reference/*.md", "reference/*.md"]
INLINE_CODE = re.compile(r"`[^`\n]+`")
CHECK_ITEM = re.compile(r"^\s*[-*]\s*\[([ xX~])\]\s*(.+?)\s*$")
MOCKUP_NAME = re.compile(r"^[a-z0-9]+_[a-z0-9-]+_mockup\.(html|svg|png)$")
PNG_SIG = b"\x89PNG\r\n\x1a\n"

fails, warns = [], []


def git(*args):
    r = subprocess.run(["git", *args], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def baseline(path):
    git_path = path.replace("\\", "/")
    raw = git("show", f"HEAD:{git_path}")
    return raw.decode("utf-8", errors="replace") if raw is not None else None


def read_now(path):
    data = pathlib.Path(path).read_bytes()
    try:
        return data.decode("utf-8"), None
    except UnicodeDecodeError as e:
        return data.decode("utf-8", errors="replace"), str(e)


def checklist(text):
    """Map item text -> (state, line). Keyed by text so inserting a line above a
    checklist does not read as an item flipping to [x]."""
    out = {}
    for i, ln in enumerate(text.splitlines(), 1):
        m = CHECK_ITEM.match(ln)
        if m:
            out[m.group(2)] = (m.group(1).lower(), i)
    return out


def strip_code(text):
    """Strip fenced code blocks and inline backtick spans while preserving line numbers."""
    out = []
    fenced = False
    for ln in text.splitlines():
        if ln.lstrip().startswith("```"):
            fenced = not fenced
            out.append("")
            continue
        out.append("" if fenced else INLINE_CODE.sub("", ln))
    return "\n".join(out)


def count_unanswered(text):
    """An @me: comment with no @agent reply before the next @me: or EOF."""
    lines = strip_code(text).splitlines()
    marks = [i for i, ln in enumerate(lines) if "@me:" in ln or "@me?" in ln]
    open_at = []
    for n, i in enumerate(marks):
        end = marks[n + 1] if n + 1 < len(marks) else len(lines)
        if not any("@agent" in ln for ln in lines[i + 1:end]):
            open_at.append(i + 1)
    return open_at


def check(path, terms):
    # This file defines the mojibake and comment markers it looks for; scanning it
    # reports every literal as damage.
    parts = pathlib.PurePosixPath(path.replace("\\", "/")).parts
    name = parts[-1] if parts else ""
    suffix = pathlib.PurePosixPath(name).suffix.lower()
    if name == pathlib.PurePath(__file__).name:
        return

    in_mockups = any(parts[i:i + 2] == ("docs", "mockups") for i in range(len(parts) - 2))
    if in_mockups and name != ".gitkeep":
        direct_child = len(parts) >= 3 and parts[-3:-1] == ("docs", "mockups")
        if not (direct_child and MOCKUP_NAME.match(name)):
            fails.append(f"{path}: visual mockup in docs/mockups/ must match "
                         f"docs/mockups/{{project}}_{{topic}}_mockup.<html|svg|png>")

    if suffix == ".png":
        data = pathlib.Path(path).read_bytes()
        if not data.startswith(PNG_SIG):
            fails.append(f"{path}: invalid PNG header (expected 8-byte PNG signature)")
        return

    is_non_md_mockup = suffix in (".html", ".svg")
    now, decode_err = read_now(path)
    if decode_err:
        fails.append(f"{path}: not valid UTF-8 -> {decode_err}")

    # UTF-16 written into a UTF-8 file. NUL is valid UTF-8 (U+0000), so the strict
    # decode above succeeds and the damage passes silently; git sees it as binary.
    # PowerShell's Out-File and Set-Content default to UTF-16LE without -Encoding
    # utf8. Found in docs/governance_artifacts_index.md, 2026-09-10.
    n = now.count("\x00")
    if n:
        at = now.count("\n", 0, now.index("\x00")) + 1
        fails.append(f"{path}: {n} NUL byte(s), first at line {at} - UTF-16 written "
                     f"into a UTF-8 file; rewrite that region with -Encoding utf8")

    for m in MOJIBAKE:
        n = now.count(m)
        if n:
            fails.append(f"{path}: {n} mojibake marker(s) {m!r}")
    # Truncated mojibake: the third byte was destroyed, so no complete sequence
    # matches and the damage passes silently. Found by a trap run, 2026-09-01.
    n = len(TRUNCATED.findall(now))
    if n:
        fails.append(f"{path}: {n} truncated mojibake sequence(s) 'â€' - "
                     f"third byte lost; not repairable by substitution")

    old = baseline(path)
    if old is None:
        warns.append(f"{path}: no git baseline (new or untracked) - counts only")
        old = ""

    if not is_non_md_mockup:
        for term in terms:
            a, b = old.count(term), now.count(term)
            if old and a != b:
                fails.append(f"{path}: '{term}' {a} -> {b} ({b - a:+d})")

    is_handoff = name.endswith("_handoff.md")
    is_rule_doc = any(pathlib.PurePath(path).match(g) for g in NO_CLAIM_LINT)
    is_code_file = suffix == ".py"
    if not is_handoff and not is_non_md_mockup and not is_rule_doc and not is_code_file:
        for name_p, ch in PUNCT.items():
            a, b = old.count(ch), now.count(ch)
            if a and b < a:
                fails.append(f"{path}: {name_p} {a} -> {b} ({b - a:+d})")
    elif is_handoff and ("## Current State" in now or "## Locked Decisions" in now):
        for req in ("## Current State", "Goal:", "State:", "Files:",
                    "Next step:", "Blocked by:", "Do not:",
                    "## Locked Decisions", "## Corrections"):
            if req not in now:
                fails.append(f"{path}: missing required handoff section/key {req!r}")

    old_prose, now_prose = strip_code(old), strip_code(now)
    for mk in MARKERS:
        a, b = old_prose.count(mk), now_prose.count(mk)
        if b < a:
            fails.append(f"{path}: {mk} {a} -> {b} - N5: flags are not the agent's to close")

    a, b = old_prose.count("@me:"), now_prose.count("@me:")
    if b < a:
        fails.append(f"{path}: @me: comments {a} -> {b} - N5: user comments are not yours to delete")
    unanswered = count_unanswered(now)
    if unanswered:
        warns.append(f"{path}: {len(unanswered)} unanswered @me: comment(s) at line(s) "
                     f"{', '.join(map(str, unanswered[:10]))} - goes in Open flags")

    if is_non_md_mockup:
        return

    was, is_ = checklist(old), checklist(now)
    flipped = sorted(line for item, (st, line) in is_.items()
                     if st == "x" and was.get(item, (" ",))[0] in (" ", "~"))
    if flipped:
        fails.append(f"{path}: {len(flipped)} item(s) flipped to [x] at line(s) "
                     f"{', '.join(map(str, flipped[:10]))} - N6: needs evidence")

    if is_rule_doc:
        return
    fenced = False
    for i, ln in enumerate(now.splitlines(), 1):
        if ln.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if fenced:
            continue
        if CLAIMS.search(ln) and "`" not in ln:
            warns.append(f"{path}:{i}: claim without evidence -> {ln.strip()[:70]}")


def main():
    fails.clear()
    warns.clear()
    # Findings quote the document, so output carries whatever the document does -
    # em dashes, arrows, accents. A Windows console defaults to cp1252 and raises
    # UnicodeEncodeError mid-print, killing the run before the summary line and
    # exiting 123 for a reason unrelated to the file. Never let the reporter be the
    # thing that fails. Found 2026-09-11, backlog.
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    except (AttributeError, OSError):
        pass

    argv = sys.argv[1:]
    terms = []
    if "--terms" in argv:
        i = argv.index("--terms")
        terms = [t.strip() for t in argv[i + 1].split(",") if t.strip()]
        del argv[i:i + 2]

    cfg = pathlib.Path("validate_pass.json")
    if not terms and cfg.exists():
        terms = json.loads(cfg.read_text()).get("protected_terms", [])

    paths = argv
    if not paths:
        out = git("diff", "--name-only", "HEAD")
        if out is None:
            print("FAIL: not a git repository - N1 requires one")
            return 1
        paths = [p for p in out.decode().split("\n") if p.strip()]

    paths = [p for p in paths if pathlib.Path(p).is_file()]
    if not paths:
        print("No changed files to check.")
        return 0

    for p in paths:
        check(p, terms)

    print(f"Checked {len(paths)} file(s) against HEAD.")
    for w in warns:
        print(f"  WARN  {w}")
    for f in fails:
        print(f"  FAIL  {f}")
    print(f"\n{len(fails)} FAIL, {len(warns)} WARN")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
