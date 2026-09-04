#!/usr/bin/env python3
"""
validate_pass.py - post-run check for agent edits.

Compares the working tree against git HEAD and fails on the damage patterns
that agents actually produce. Run after every pass; paste the output.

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
CLAIMS = re.compile(r"\b(verified|tested|confirmed|validated)\b", re.I)
# Files that legitimately discuss the claim words instead of making claims.
NO_CLAIM_LINT = ["AGENTS.md", "AGENTS.core.md", "*/rules/*.md", "rules/*.md",
                 "*/reference/*.md", "reference/*.md"]
CHECKED = re.compile(r"^\s*[-*]\s*\[[xX]\]")

fails, warns = [], []


def git(*args):
    r = subprocess.run(["git", *args], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def baseline(path):
    raw = git("show", f"HEAD:{path}")
    return raw.decode("utf-8", errors="replace") if raw is not None else None


def read_now(path):
    data = pathlib.Path(path).read_bytes()
    try:
        return data.decode("utf-8"), None
    except UnicodeDecodeError as e:
        return data.decode("utf-8", errors="replace"), str(e)


def count_checked(text):
    return [i for i, ln in enumerate(text.splitlines(), 1) if CHECKED.match(ln)]


def check(path, terms):
    now, decode_err = read_now(path)
    if decode_err:
        fails.append(f"{path}: not valid UTF-8 -> {decode_err}")

    for m in MOJIBAKE:
        n = now.count(m)
        if n:
            fails.append(f"{path}: {n} mojibake marker(s) {m!r}")

    old = baseline(path)
    if old is None:
        warns.append(f"{path}: no git baseline (new or untracked) - counts only")
        old = ""

    for term in terms:
        a, b = old.count(term), now.count(term)
        if old and a != b:
            fails.append(f"{path}: '{term}' {a} -> {b} ({b - a:+d})")

    for name, ch in PUNCT.items():
        a, b = old.count(ch), now.count(ch)
        if a and b < a:
            fails.append(f"{path}: {name} {a} -> {b} ({b - a:+d})")

    for mk in MARKERS:
        a, b = old.count(mk), now.count(mk)
        if b < a:
            fails.append(f"{path}: {mk} {a} -> {b} - N5: flags are not the agent's to close")

    flipped = sorted(set(count_checked(now)) - set(count_checked(old)))
    if flipped:
        fails.append(f"{path}: {len(flipped)} item(s) flipped to [x] at line(s) "
                     f"{', '.join(map(str, flipped[:10]))} - N6: needs evidence")

    if any(pathlib.PurePath(path).match(g) for g in NO_CLAIM_LINT):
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
