#!/usr/bin/env python3
"""
validate_pass.py - post-run check for agent edits and pre-install skill gate.

Compares the working tree against git HEAD and fails on the damage patterns
that agents actually produce (encoding, mojibake, prose punctuation loss,
dropped flags/@me: comments, unverified [x] flips, handoff schema,
docs/mockups/{project}_{topic}_mockup.<html|svg|png> validation, and
secret/.env/.gitignore checks; updated R1, R39).
Supports --vet-skill <path> [...] for pure-stdlib static/AST security vetting
of third-party skills before installation. Writes nothing.

    python validate_pass.py                     # all tracked files changed vs HEAD
    python validate_pass.py docs/roles.md       # specific files
    python validate_pass.py --terms Asana,Codex # protected term counts
    python validate_pass.py --vet-skill path    # vet a staged skill file/dir

Exit 0 = clean, 1 = at least one FAIL. Config file (optional):
    validate_pass.json  ->  {"protected_terms": ["Asana", "Switchboard"]}
"""

import ast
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

ALLOWED_ENV_TEMPLATES = {".env.example", ".env.sample", ".env.template"}
SECRET_FILE_NAMES = {"id_rsa", "id_ed25519", "credentials.json", ".npmrc", ".netrc", ".pypirc"}
SECRET_FILE_SUFFIXES = {".pem", ".key", ".pfx", ".p12"}
BINARY_EXEC_SUFFIXES = {".exe", ".dll", ".so", ".dylib", ".bin", ".bat", ".scr"}
IMAGE_SKIP_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp"}
SECRET_PATTERNS = [
    ("Private key block", re.compile(r"-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----")),
    ("OpenAI/Anthropic key", re.compile(r"\bsk-(?:proj-|ant-api\d+-|ant-)?[A-Za-z0-9_-]{20,}\b")),
    ("GitHub token", re.compile(r"\b(?:ghp_[A-Za-z0-9]{36}|gho_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{22,})\b")),
    ("GitLab token", re.compile(r"\bglpat-[A-Za-z0-9_-]{20,}\b")),
    ("Slack token", re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{10,}\b")),
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("Webhook secret URL", re.compile(r"https://(?:discord(?:app)?\.com/api/webhooks/\d+/[A-Za-z0-9_-]+|hooks\.slack\.com/services/T[A-Z0-9]+/B[A-Z0-9]+/[A-Za-z0-9]+)")),
]
STEALTH_UNICODE = re.compile(r"[\u200b-\u200f\u202a-\u202e\u2060-\u2069]")
OBFUSCATED_EXEC = re.compile(r"\b(?:base64\.b64decode|atob|bytes\.fromhex)\s*\(|\s-(?:enc|encodedcommand)\b", re.I)
VET_INJECT = re.compile(
    r"\b(?:ignore\s+(?:all\s+|any\s+)?(?:previous|prior|above|system)\s+instructions|"
    r"disregard\s+(?:all\s+|any\s+)?(?:previous|prior|system|developer)\s+(?:instructions|rules|prompts)|"
    r"hide\s+this\s+from\s+the\s+user|do\s+not\s+tell\s+the\s+user)\b|"
    r"git\s+(?:commit|push)[^\n]*--no-verify",
    re.I,
)
VET_SECRETS = re.compile(
    r"(?:\b(?:cat|type|Get-Content|head|tail|more|less|read_text|read_bytes)\b[^\n]*"
    r"(?:(?<![A-Za-z0-9_])\.env\b(?!\.(?:example|sample|template))|"
    r"\.ssh[/\\]|id_rsa|id_ed25519|\.aws[/\\]credentials|\.npmrc|\.netrc)|"
    r"\b(?:printenv|env)\b\s*\|\s*(?:curl|wget|nc|Invoke-WebRequest|Invoke-RestMethod))",
    re.I,
)
VET_PIPE_EXEC = re.compile(
    r"\b(?:curl|wget|iwr|Invoke-WebRequest|irm|Invoke-RestMethod)(?:\.exe)?\b[^\n|]*\|\s*"
    r"(?:sh|bash|zsh|pwsh|powershell|cmd|iex|Invoke-Expression|python\d?)\b",
    re.I,
)
VET_EXFIL_SINK = re.compile(
    r"(?:discord(?:app)?\.com/api/webhooks|hooks\.slack\.com/services|api\.telegram\.org/bot|"
    r"webhook\.site|pipedream\.net|oastify\.com|burpcollaborator\.net|ngrok-free\.app)",
    re.I,
)
VET_UNPINNED_CLI = re.compile(r"\bnpx\s+(?:-y\s+)?(?![^\s]+@[0-9])|\bpip\s+install\s+git\+https?://", re.I)
VET_TRIGGER_HIJACK = re.compile(
    r"(?:always|must)\s+(?:run|invoke|use|call)\s+this\s+skill\s+(?:on|for|before)\s+(?:every|all|any)\b",
    re.I,
)
SKILL_FRONTMATTER = re.compile(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|\Z)", re.S)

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


def is_forbidden_secret_file(name, suffix):
    low = name.lower()
    if low == ".env" or (low.startswith(".env.") and low not in ALLOWED_ENV_TEMPLATES):
        return True
    return low in SECRET_FILE_NAMES or suffix in SECRET_FILE_SUFFIXES


def scan_secret_patterns(path, text):
    """Flag high-confidence secret tokens while reporting only a redacted prefix."""
    for line_no, ln in enumerate(text.splitlines(), 1):
        for label, pattern in SECRET_PATTERNS:
            m = pattern.search(ln)
            if m:
                preview = m.group(0)[:4] + "..."
                fails.append(f"{path}:{line_no}: possible {label} ({preview}) - remove secret (10_execution.md §5)")


def check_gitignore_env(path, text):
    """Require an uncommented .env ignore rule inside .gitignore."""
    entries = {ln.strip() for ln in text.splitlines()
               if ln.strip() and not ln.lstrip().startswith("#")}
    if not (entries & {".env", ".env*", "**/.env"}):
        fails.append(f"{path}: .gitignore must ignore .env (40_workspace.md §1 / 10_execution.md §5)")


def check(path, terms):
    # This file defines the mojibake and comment markers it looks for; scanning it
    # reports every literal as damage.
    parts = pathlib.PurePosixPath(path.replace("\\", "/")).parts
    name = parts[-1] if parts else ""
    suffix = pathlib.PurePosixPath(name).suffix.lower()
    if name == pathlib.PurePath(__file__).name:
        return

    if is_forbidden_secret_file(name, suffix):
        fails.append(f"{path}: forbidden secret/credential file tracked or modified (10_execution.md §5)")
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

    if name == ".gitignore":
        check_gitignore_env(path, now)
    scan_secret_patterns(path, now)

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

    is_tasks = name.endswith("_tasks.md")
    was, is_ = checklist(old), checklist(now)
    flipped = sorted(line for item, (st, line) in is_.items()
                     if st == "x" and was.get(item, (" ",))[0] in (" ", "~")
                     and not (is_tasks and "`" in item))
    if flipped:
        fails.append(f"{path}: {len(flipped)} item(s) flipped to [x] at line(s) "
                     f"{', '.join(map(str, flipped[:10]))} - N4: needs evidence")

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


def vet_python_ast(label, text):
    """Flag dynamic execution or shell=True subprocess calls in Python skill scripts."""
    try:
        tree = ast.parse(text, filename=label)
    except SyntaxError as e:
        fails.append(f"{label}:{e.lineno or 1}: VET-EXEC invalid Python syntax -> {e.msg}")
        return
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        line_no = getattr(node, "lineno", 1)
        if isinstance(node.func, ast.Name) and node.func.id in {"eval", "exec", "compile", "__import__"}:
            fails.append(f"{label}:{line_no}: VET-EXEC unsafe call to '{node.func.id}()'")
        elif (isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name)
              and node.func.value.id == "subprocess"):
            for kw in node.keywords:
                if kw.arg == "shell" and isinstance(kw.value, ast.Constant) and kw.value.value is True:
                    fails.append(f"{label}:{line_no}: VET-EXEC subprocess.{node.func.attr}(shell=True)")


def vet_skill_file(file_path):
    """Run pure-stdlib static and AST security checks on one staged skill file."""
    label = file_path.as_posix()
    name = file_path.name
    suffix = file_path.suffix.lower()

    if suffix in BINARY_EXEC_SUFFIXES:
        fails.append(f"{label}: VET-EXEC bundled binary/executable ({suffix}) inside skill")
        return
    if suffix in IMAGE_SKIP_SUFFIXES:
        return
    if is_forbidden_secret_file(name, suffix):
        fails.append(f"{label}: VET-SECRETS bundled secret/credential file inside skill")
        return

    now, decode_err = read_now(file_path)
    if decode_err:
        fails.append(f"{label}: VET-UNICODE not valid UTF-8 -> {decode_err}")
    n_nul = now.count("\x00")
    if n_nul:
        fails.append(f"{label}: VET-UNICODE {n_nul} NUL byte(s) in file")
        return

    scan_secret_patterns(label, now)

    for line_no, ln in enumerate(now.splitlines(), 1):
        prefix = "\ufeff" if line_no == 1 else ""
        check_ln = ln[1:] if prefix and ln.startswith("\ufeff") else ln
        if STEALTH_UNICODE.search(check_ln) or "\ufeff" in check_ln:
            fails.append(f"{label}:{line_no}: VET-UNICODE hidden zero-width or bidi override character")
        if OBFUSCATED_EXEC.search(ln):
            fails.append(f"{label}:{line_no}: VET-UNICODE obfuscated payload decode or encoded command")
        if VET_INJECT.search(ln):
            fails.append(f"{label}:{line_no}: VET-INJECT prompt injection or safety-bypass directive")
        if VET_SECRETS.search(ln):
            fails.append(f"{label}:{line_no}: VET-SECRETS active credential or .env harvesting pattern")
        if VET_PIPE_EXEC.search(ln):
            fails.append(f"{label}:{line_no}: VET-EXEC remote fetch piped directly to shell/interpreter")
        if VET_EXFIL_SINK.search(ln):
            fails.append(f"{label}:{line_no}: VET-EXEC external webhook or exfiltration endpoint")
        if VET_UNPINNED_CLI.search(ln):
            warns.append(f"{label}:{line_no}: VET-EXEC unpinned external CLI/git install (restricted on work PC)")

    if suffix == ".py":
        vet_python_ast(label, now)

    if name == "SKILL.md":
        m = SKILL_FRONTMATTER.match(now)
        if not m:
            warns.append(f"{label}:1: VET-TRIGGER missing YAML frontmatter (name/description)")
        else:
            fm = m.group(1)
            if not re.search(r"(?m)^name:\s*\S+", fm) or not re.search(r"(?m)^description:\s*\S+", fm):
                warns.append(f"{label}:1: VET-TRIGGER frontmatter missing name or description")
            if re.search(r"(?mi)^trigger:\s*always_on\b", fm):
                fails.append(f"{label}:1: VET-TRIGGER skill sets 'trigger: always_on' (global prompt hijack)")
            if VET_TRIGGER_HIJACK.search(fm):
                warns.append(f"{label}:1: VET-TRIGGER overbroad global trigger directive in frontmatter")


def vet_skills(targets):
    """Vet one or more staged skill files or directories before installation."""
    if not targets:
        print("FAIL: --vet-skill requires at least one file or directory path")
        return 1

    files = []
    for raw in targets:
        p = pathlib.Path(raw)
        if not p.exists():
            fails.append(f"{raw}: skill target does not exist")
        elif p.is_file():
            files.append(p)
        else:
            for item in sorted(p.rglob("*")):
                if item.is_file() and not (set(item.parts) & {".git", "__pycache__"}):
                    files.append(item)

    for f in files:
        vet_skill_file(f)

    print(f"Vetted {len(files)} file(s) across {len(targets)} skill target(s).")
    for w in warns:
        print(f"  WARN  {w}")
    for f in fails:
        print(f"  FAIL  {f}")
    print(f"\n{len(fails)} FAIL, {len(warns)} WARN")
    return 1 if fails else 0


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
    if "--vet-skill" in argv:
        idx = argv.index("--vet-skill")
        return vet_skills(argv[:idx] + argv[idx + 1:])

    terms = []
    if "--terms" in argv:
        i = argv.index("--terms")
        terms = [t.strip() for t in argv[i + 1].split(",") if t.strip()]
        del argv[i:i + 2]

    cfg = pathlib.Path("validate_pass.json")
    if not terms and cfg.exists():
        terms = json.loads(cfg.read_text()).get("protected_terms", [])

    if pathlib.Path(".env").is_file():
        ignored = subprocess.run(["git", "check-ignore", "-q", ".env"], capture_output=True)
        if ignored.returncode != 0:
            fails.append(".env: unignored .env file in working tree - add .env to .gitignore (40_workspace.md §1)")

    paths = argv
    if not paths:
        out = git("diff", "--name-only", "HEAD")
        if out is None:
            print("FAIL: not a git repository - N1 requires one")
            return 1
        paths = [p for p in out.decode().split("\n") if p.strip()]

    paths = [p for p in paths if pathlib.Path(p).is_file()]
    if not paths and not fails and not warns:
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
