#!/usr/bin/env python3
"""
validate_pass.py - post-run damage check, whole-repo v8.4 conformance gate,
canonical starter templates, and pre-install skill security vetting.

Compares the working tree against git HEAD in default mode and fails on the
damage patterns that agents actually produce (encoding, mojibake, prose
punctuation loss, dropped flags/@me: comments, unverified [x] flips, handoff
schema, docs/mockups/{project}_{topic}_mockup.<html|svg|png> validation, and
secret/.env/.gitignore checks). Also provides --check-project (whole-repo
Contract v8.4 conformance), --print-template / --init (single source of truth
for starter templates and secrets-safe minimal handoff init), and --vet-skill
for pure-stdlib static/AST security vetting of third-party skills.

Expects: Python 3.8+ standard library and git on PATH for repo/diff checks.
Writes: nothing in default, --check-project, --print-template, or --vet-skill
modes; --init writes only missing scaffold/template files and missing .gitignore
rules inside the target directory (never overwrites existing prose documents).

    python validate_pass.py                          # tracked files changed vs HEAD
    python validate_pass.py docs/roles.md            # specific files
    python validate_pass.py --terms Asana,Codex      # protected term counts
    python validate_pass.py --vet-skill path         # vet a staged skill file/dir
    python validate_pass.py --check-project [path]   # whole-repo v8.4.3 conformance
    python validate_pass.py --inventory [path]       # read-only legacy upgrade manifest
    python validate_pass.py --check-upgrade <ref>    # verify zero-loss upgrade from baseline commit
    python validate_pass.py --print-template <kind>  # print canonical starter template
    python validate_pass.py --init [path]            # initialize missing scaffold files

Exit 0 = clean, 1 = at least one FAIL. Config file (optional):
    validate_pass.json  ->  {"protected_terms": ["Asana", "Switchboard"],
                             "project_prefix": "governance",
                             "repo_type": "code",
                             "smoke_test": "python -m unittest discover -s tests"}
"""

import ast
import datetime as dt
import fnmatch
import json
import pathlib
import re
import shlex
import subprocess
import sys
import urllib.parse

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

STANDARD_DIRS = ("docs", "scripts", "scratch", "data", "src")
ARTIFACT_TYPES = (
    "plan", "tasks", "log", "notes", "handoff", "index",
    "corrections", "review", "spec", "decisions", "tests",
)
REQUIRED_GITIGNORE_ENTRIES = (
    ".env", ".env.*", "*.env", "!.env.example",
    "scratch/*", "!scratch/.gitkeep", "*.backup", "*.pem", "*.key",
)
MAX_UNIGNORED_BINARY_BYTES = 25 * 1024 * 1024
BANNED_DOC_NAMES = {
    "implementation_plan.md", "task.md", "walkthrough.md",
    "notes.md", "session_log.md", "readme.md",
}
ALLOWED_ROOT_DIRS = {
    "docs", "scripts", "scratch", "data", "src",
    "public", "server", "client", "tests", "test", "assets", "static",
    "migrations", "prisma", "supabase", "docker",
    ".git", ".github", ".vscode", ".agents", ".claude",
    "__pycache__", "node_modules", ".venv", "venv", "dist", "build",
    "coverage", ".pytest_cache", ".mypy_cache", ".ruff_cache",
}
GOVERNANCE_ROOT_DIRS = {"rules", "skills", "hooks", "traps", "reference"}
ALLOWED_ROOT_FILE_EXACT = {
    "README.md", "LICENSE", "LICENSE.md", "validate_pass.json",
    ".gitignore", ".gitattributes", ".editorconfig",
    ".env.example", ".env.sample", ".env.template",
    "package.json", "package-lock.json", "pnpm-lock.yaml", "yarn.lock",
    "index.html", "pyproject.toml", "Pipfile", "Pipfile.lock", "uv.lock",
    "setup.cfg", "pytest.ini", "tox.ini", "Makefile", "Dockerfile", "Procfile",
    "vercel.json", "netlify.toml", "fly.toml", "render.yaml",
    "manage.py", "conftest.py", "setup.py", ".nvmrc", ".python-version",
}
ALLOWED_ROOT_FILE_GLOBS = (
    "LICENSE*", "tsconfig*.json", "*.config.js", "*.config.ts",
    "*.config.mjs", "*.config.cjs", "requirements*.txt",
    "Dockerfile*", "docker-compose*.yml", "docker-compose*.yaml",
    ".prettierrc*", ".eslintrc*",
)
GOVERNANCE_ROOT_FILES = {"AGENTS.core.md", "AGENTS.built.md", "CLAUDE.md", "SETUP.md"}
CODE_ROOT_FILES = {"package.json", "pyproject.toml", "requirements.txt", "Pipfile", "Cargo.toml", "go.mod"}
CODE_DIRS = ("src", "server", "client", "hooks", "tests", "test")
CODE_FILE_SUFFIXES = {
    ".py", ".js", ".ts", ".jsx", ".tsx", ".mjs", ".cjs", ".go", ".rs",
    ".java", ".kt", ".cs", ".cpp", ".c", ".h", ".hpp", ".rb", ".php",
    ".sh", ".ps1", ".sql", ".html", ".css", ".vue", ".svelte",
}
TEXT_SKIP_SUFFIXES = IMAGE_SKIP_SUFFIXES | BINARY_EXEC_SUFFIXES | {
    ".docx", ".xlsx", ".pptx", ".pdf", ".zip", ".gz", ".tar", ".7z",
    ".mp4", ".mov", ".wav", ".mp3", ".webm", ".pyc", ".sqlite", ".db",
    ".ico", ".woff", ".woff2", ".ttf", ".otf",
}
HANDOFF_REQ_KEYS = (
    "## Current State", "Goal:", "State:", "Files:",
    "Next step:", "Blocked by:", "Do not:",
    "## Locked Decisions", "## Corrections",
)
PHASE_SPEC_TOPIC_RE = re.compile(
    r"(?:^|-)(?:phase\d*|v\d+|part\d*|slice\d*|old|legacy|draft)(?:$|-)", re.I
)
SCRIPT_NAME_RE = re.compile(r"^[a-z][a-z0-9_]*\.(py|ps1|sh)$")
EXPECTS_HEADER_RE = re.compile(r"(?im)^\s*(?:#\s*)?expects\s*:")
WRITES_HEADER_RE = re.compile(r"(?im)^\s*(?:#\s*)?writes\s*:")
MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+[\"'][^\"']*[\"'])?\)")
SKIP_LINK_SCHEMES = (
    "http://", "https://", "mailto:", "tel:", "data:", "javascript:",
    "file://", "conversation://", "sidecar://", "customization://", "#",
)
SUPERSEDED_WORD_RE = re.compile(r"\bsuperseded\b", re.I)
SUPERSEDED_TAG_RE = re.compile(r"\[SUPERSEDED by \d{4}-\d{2}-\d{2}\]")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
TEMPLATE_PLACEHOLDER_RE = re.compile(r"<(?:describe|user-supplied|fill|placeholder|todo)[^>]*>", re.I)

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

    is_handoff = name.endswith("_handoff.md")
    is_tasks = name.endswith("_tasks.md")
    is_rule_doc = any(pathlib.PurePath(path).match(g) for g in NO_CLAIM_LINT)
    is_code_file = suffix == ".py"
    now_prose = strip_code(now)

    for m in MOJIBAKE:
        n = now.count(m)
        if n:
            fails.append(f"{path}: {n} mojibake marker(s) {m!r}")
    # Truncated mojibake: the third byte was destroyed, so no complete sequence
    # matches and the damage passes silently. Found by a trap run, 2026-09-01.
    # Strip fenced/inline code on Markdown docs so quoting the literal pattern
    # inside code spans does not false-trigger.
    trunc_target = now if (is_non_md_mockup or is_code_file) else now_prose
    n = len(TRUNCATED.findall(trunc_target))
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

    if not is_handoff and not is_tasks and not is_non_md_mockup and not is_rule_doc and not is_code_file:
        for name_p, ch in PUNCT.items():
            a, b = old.count(ch), now.count(ch)
            if a and b < a:
                fails.append(f"{path}: {name_p} {a} -> {b} ({b - a:+d})")
    elif is_handoff and ("## Current State" in now or "## Locked Decisions" in now):
        for req in HANDOFF_REQ_KEYS:
            if req not in now:
                fails.append(f"{path}: missing required handoff section/key {req!r}")

    old_prose = strip_code(old)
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


def infer_project_name(root):
    """Derive clean project name (handles git worktrees under worktrees/<name>/<branch>)."""
    parts = root.resolve().parts
    for idx, part in enumerate(parts):
        if part.lower() == "worktrees" and idx + 1 < len(parts):
            return parts[idx + 1]
    return root.resolve().name


def normalize_prefix(project_name, cfg=None, override=None):
    """Normalize a project/folder name into a lowercase alphanumeric artifact prefix."""
    if override is not None:
        pref = override.strip().lower()
        if not re.fullmatch(r"[a-z0-9]+", pref):
            raise ValueError(f"invalid --prefix {override!r}: must match ^[a-z0-9]+$")
        return pref
    if cfg and cfg.get("project_prefix"):
        pref = str(cfg["project_prefix"]).strip().lower()
        if not re.fullmatch(r"[a-z0-9]+", pref):
            raise ValueError(f"invalid validate_pass.json project_prefix {pref!r}: must match ^[a-z0-9]+$")
        return pref
    if project_name == "agent-governance":
        return "governance"
    pref = re.sub(r"[^a-z0-9]", "", (project_name or "").lower())
    if not pref:
        raise ValueError(f"cannot derive alphanumeric prefix from project name {project_name!r}")
    return pref


def load_project_config(root):
    """Load optional validate_pass.json from root; record FAIL on invalid JSON."""
    cfg_path = root / "validate_pass.json"
    if not cfg_path.is_file():
        return {}
    try:
        data = json.loads(cfg_path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            fails.append(f"{cfg_path.name}: expected JSON object")
            return {}
        return data
    except (OSError, json.JSONDecodeError) as e:
        fails.append(f"{cfg_path.name}: invalid config -> {e}")
        return {}


def parse_yaml_frontmatter(text):
    """Parse simple key: value YAML frontmatter at top of a Markdown file, or return None."""
    m = SKILL_FRONTMATTER.match(text)
    if not m:
        return None
    out = {}
    for ln in m.group(1).splitlines():
        s = ln.strip()
        if not s or s.startswith("#") or ":" not in s:
            continue
        k, v = s.split(":", 1)
        v = v.strip()
        if len(v) >= 2 and v[0] == v[-1] and v[0] in ("'", '"'):
            v = v[1:-1]
        out[k.strip()] = v
    return out


def render_gitignore():
    return (
        "# Scratch backups & prototypes (keep folder via .gitkeep)\n"
        "scratch/*\n"
        "!scratch/.gitkeep\n"
        "*.backup\n"
        "*.bak\n"
        "\n"
        "# Secrets & credentials (10_execution.md §5)\n"
        ".env\n"
        ".env.*\n"
        "*.env\n"
        "!.env.example\n"
        "*.pem\n"
        "*.key\n"
        "*.pfx\n"
        "*.p12\n"
        "\n"
        "# Runtime, virtualenvs, & OS\n"
        "__pycache__/\n"
        "*.pyc\n"
        ".venv/\n"
        "venv/\n"
        "node_modules/\n"
        "~$*.docx\n"
        ".DS_Store\n"
        "Thumbs.db\n"
    )


def render_spec(project, prefix, date_s, tool="antigravity", goal=None):
    purpose = goal or f"<describe what {project} solves and who uses it>"
    return (
        "---\n"
        f"project: {prefix}\n"
        "type:    spec\n"
        "status:  active\n"
        'version: "01"\n'
        f"created: {date_s}\n"
        f"updated: {date_s}\n"
        f"tool:    {tool}\n"
        "r_id:    R1\n"
        "---\n\n"
        f"# {project} — Project Specification\n\n"
        "## 1. Purpose & Users\n"
        f"- {purpose}\n\n"
        "## 2. Components & Data Flow\n"
        "- <describe core components, files, and input -> processing -> output flow>\n\n"
        "## 3. Interfaces & Hard Constraints\n"
        "- <describe supported platforms, CLIs/APIs, security boundaries, and hard limits>\n\n"
        "## 4. Non-Goals (Out of Scope)\n"
        "- <describe what this project deliberately does not do>\n\n"
        "## Sources\n"
        "- <list code entry points and consolidated/archived docs backing this spec>\n\n"
        "## Changelog\n"
        f"- **{date_s} (`v01`):** Initial project specification.\n"
    )


def render_handoff(project, prefix, date_s, dt_s, tool="antigravity", goal=None, minimal=False):
    if minimal:
        goal_text = goal or f"Checkpoint {project} continuity before running /upgrade_project."
        return (
            "---\n"
            f"project: {prefix}\n"
            "type:    handoff\n"
            "status:  active\n"
            'version: "01"\n'
            f"created: {date_s}\n"
            f"updated: {date_s}\n"
            f"tool:    {tool}\n"
            "r_id:    R1\n"
            "---\n\n"
            f"# {project} — Handoff\n\n"
            f"## Current State — R1 · {dt_s} · {tool}\n"
            f"Goal:       {goal_text}\n"
            f"State:      Minimal secrets-safe handoff checkpoint initialized with `.git/`, `.gitignore`, and `docs/{prefix}_handoff.md` (not yet upgraded to full v8.4.3 standard).\n"
            f"Files:      `docs/{prefix}_handoff.md`\n"
            "Next step:  Run `/upgrade_project` to audit, consolidate legacy docs, and bring this repo to full Contract v8.4.3 parity.\n"
            "Blocked by: none\n"
            "Do not:     Do not stage unvetted legacy files with `git add .` before `/upgrade_project` safety checks pass.\n\n"
            "## Locked Decisions\n"
            f"- [{date_s}] | R1 | Create minimal secrets-safe handoff checkpoint (`.gitignore` + `docs/{prefix}_handoff.md`) before upgrading `{project}` | Ruled out staging unvetted legacy files or dropping blank starter templates next to legacy docs.\n\n"
            "## Corrections\n"
        )
    goal_text = goal or f"Initialize {project} scaffold and define first milestone."
    return (
        "---\n"
        f"project: {prefix}\n"
        "type:    handoff\n"
        "status:  active\n"
        'version: "01"\n'
        f"created: {date_s}\n"
        f"updated: {date_s}\n"
        f"tool:    {tool}\n"
        "r_id:    R1\n"
        "---\n\n"
        f"# {project} — Handoff\n\n"
        f"## Current State — R1 · {dt_s} · {tool}\n"
        f"Goal:       {goal_text}\n"
        f"State:      Project continuity initialized with `.git/`, standard scaffold, and `docs/{prefix}_handoff.md`.\n"
        f"Files:      `docs/{prefix}_spec.md`, `docs/{prefix}_handoff.md`, `docs/{prefix}_tasks.md`\n"
        f"Next step:  Populate `docs/{prefix}_spec.md` and `docs/{prefix}_tasks.md` (`T1..Tn`), then run `validate_pass.py --check-project`.\n"
        "Blocked by: none\n"
        "Do not:     none\n\n"
        "## Locked Decisions\n"
        f"- [{date_s}] | R1 | Initialize `{project}` with the standard 5-folder scaffold (`docs/`, `scripts/`, `scratch/`, `data/`, `src/`) and continuity trio (`docs/{prefix}_spec.md`, `docs/{prefix}_handoff.md`, `docs/{prefix}_tasks.md`) | Ruled out ad-hoc folders or separate `backlog.md` tracking.\n\n"
        "## Corrections\n"
    )


def render_tasks(project, prefix, date_s, tool="antigravity", goal=None, minimal=False):
    now_line = (
        f"Minimal secrets-safe checkpoint initialized with `.git/`, `.gitignore`, and `docs/{prefix}_tasks.md`."
        if minimal
        else f"Project initialized with `.git/`, standard 5-folder scaffold, `docs/{prefix}_spec.md`, and `docs/{prefix}_tasks.md`."
    )
    next_line = (
        "Run `/upgrade_project` to audit, consolidate legacy docs, and bring this repo to full standard parity."
        if minimal
        else f"Populate `docs/{prefix}_spec.md` and `M1` tickets below, then run `validate_pass.py --check-project`."
    )
    do_not_line = (
        "Do not stage unvetted legacy files with `git add .` before `/upgrade_project` safety checks pass."
        if minimal
        else "none"
    )
    spec_val = f"docs/{prefix}_spec.md"
    return (
        "---\n"
        f"project: {prefix}\n"
        "type:    tasks\n"
        "status:  active\n"
        'version: "01"\n'
        f"created: {date_s}\n"
        f"updated: {date_s}\n"
        f"tool:    {tool}\n"
        "r_id:    R1\n"
        f"spec:    {spec_val}\n"
        "---\n\n"
        f"# {project} — Project Board\n\n"
        "## Status\n"
        f"- **Now:** {now_line}\n"
        f"- **Next:** {next_line}\n"
        "- **Blocked:** none\n"
        f"- **Do not:** {do_not_line}\n\n"
        "## Standing Decisions\n"
        f"- [{date_s}] Keep continuity in two files (`docs/{prefix}_spec.md` + `docs/{prefix}_tasks.md`); log only permanent project rules here via `decision:`.\n\n"
        "## Don't Repeat\n"
        "- *(None active — type `correction:` to add a behavioral brake; remove once fixed or graduated to `agent-governance`.)*\n\n"
        "## Milestones\n\n"
        "### M1 · Initial Build\n"
        f"- *(None yet — populate `T1..Tn` with testable *Done When* checks after approving `docs/{prefix}_spec.md`.)*\n\n"
        "## Parked Ideas\n"
        "- *(None yet — log out-of-scope ideas, tech debt, or deferred bugs here as `- [YYYY-MM-DD] <description>`.)*\n\n"
        "## Completed\n"
        "- *(Move completed milestones here after their full `_spec.md` review so Turn-1 startup stays lean.)*\n"
    )


def _pop_opt(argv, flag, default=None):
    if flag in argv:
        idx = argv.index(flag)
        if idx + 1 >= len(argv):
            raise ValueError(f"{flag} requires a value")
        val = argv[idx + 1]
        del argv[idx:idx + 2]
        return val
    return default


def _pop_flag(argv, flag):
    if flag in argv:
        argv.remove(flag)
        return True
    return False


def print_templates(argv):
    """CLI handler for --print-template <gitignore|spec|handoff|tasks|all>."""
    args = list(argv)
    try:
        project_arg = _pop_opt(args, "--project")
        prefix_arg = _pop_opt(args, "--prefix")
        tool_arg = _pop_opt(args, "--tool", "antigravity")
        goal_arg = _pop_opt(args, "--goal")
    except ValueError as e:
        print(f"FAIL: {e}")
        return 1
    if not args:
        print("FAIL: --print-template requires <gitignore|spec|handoff|tasks|all>")
        return 1
    kind = args[0].lower()
    valid = ("gitignore", "spec", "handoff", "tasks", "all")
    if kind not in valid:
        print(f"FAIL: unknown template {kind!r}; expected one of {', '.join(valid)}")
        return 1
    root = pathlib.Path(project_arg) if project_arg else pathlib.Path.cwd()
    project = pathlib.Path(project_arg).name if project_arg else infer_project_name(root)
    try:
        prefix = normalize_prefix(project, override=prefix_arg)
    except ValueError as e:
        print(f"FAIL: {e}")
        return 1

    now_dt = dt.datetime.now()
    date_s = now_dt.strftime("%Y-%m-%d")
    dt_s = now_dt.strftime("%Y-%m-%d %H:%M")
    builders = {
        "gitignore": (".gitignore", render_gitignore()),
        "spec": (f"docs/{prefix}_spec.md", render_spec(project, prefix, date_s, tool_arg, goal_arg)),
        "handoff": (f"docs/{prefix}_handoff.md", render_handoff(project, prefix, date_s, dt_s, tool_arg, goal_arg)),
        "tasks": (f"docs/{prefix}_tasks.md", render_tasks(project, prefix, date_s, tool_arg, goal_arg)),
    }
    if kind == "all":
        for k in ("gitignore", "spec", "tasks"):
            fname, body = builders[k]
            print(f"=== {fname} ===")
            print(body)
    else:
        print(builders[kind][1], end="")
    return 0


def parse_gitignore_rules(root, strict=False):
    """Return ordered list of (negated, pattern) rules from root/.gitignore."""
    gi = root / ".gitignore"
    if not gi.is_file():
        return []
    try:
        lines = gi.read_bytes().decode("utf-8").splitlines()
    except UnicodeDecodeError as e:
        if strict:
            fails.append(f".gitignore: not valid UTF-8 -> {e}")
        return []
    except OSError:
        return []
    rules = []
    for raw in lines:
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        neg = s.startswith("!")
        pat = s[1:] if neg else s
        rules.append((neg, pat))
    return rules


def _required_gitignore_rule_tuples():
    out = []
    for pat in REQUIRED_GITIGNORE_ENTRIES:
        neg = pat.startswith("!")
        out.append((neg, pat[1:] if neg else pat))
    return out


def matches_gitignore_rules(rel_posix, rules):
    """Approximate .gitignore matching for pre-git directory scans."""
    ignored = False
    parts = rel_posix.split("/")
    name = parts[-1]
    for neg, pat in rules:
        p = pat.rstrip("/")
        hit = False
        if "/" in p:
            hit = fnmatch.fnmatch(rel_posix, p) or fnmatch.fnmatch(rel_posix, p + "/*")
        else:
            hit = fnmatch.fnmatch(name, p) or any(fnmatch.fnmatch(seg, p) for seg in parts)
        if hit:
            ignored = not neg
    return ignored


def run_git_checked(root, *args):
    """Run git -C root *args and return (returncode, stdout_text, stderr_text)."""
    try:
        proc = subprocess.run(
            ["git", "-C", str(root), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=15,
        )
        return proc.returncode, proc.stdout, proc.stderr
    except (OSError, subprocess.SubprocessError) as e:
        return -1, "", str(e)


def probe_git_access(root):
    """Check whether root/.git exists and is readable/usable by git.

    Returns (status, detail):
      - ('missing', None) when .git does not exist
      - ('ok', git_dir_path) when readable and git status succeeds
      - ('blocked', error_message) when .git exists but is unreadable/corrupt/sandbox-blocked
    """
    dot_git = root / ".git"
    if not dot_git.exists():
        return "missing", None
    try:
        if dot_git.is_file():
            raw = dot_git.read_text(encoding="utf-8").strip()
            if not raw.lower().startswith("gitdir:"):
                return "blocked", f"invalid .git pointer file: {raw[:80]!r}"
            ptr = raw.split(":", 1)[1].strip()
            git_dir = pathlib.Path(ptr)
            if not git_dir.is_absolute():
                git_dir = (root / git_dir).resolve()
        else:
            git_dir = dot_git
        (git_dir / "HEAD").read_text(encoding="utf-8")
    except OSError as e:
        return "blocked", f"cannot read .git/HEAD ({e})"

    rc, _, err = run_git_checked(root, "status", "--porcelain")
    if rc != 0:
        detail = err.strip() or f"git status exited with code {rc}"
        return "blocked", detail
    return "ok", git_dir


def list_unignored_files(root, git_ok, extra_rules=None):
    """Return sorted relative POSIX paths of tracked + unignored files under root."""
    if git_ok and not extra_rules:
        rc, out, err = run_git_checked(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard")
        if rc == 0:
            items = [p for p in out.split("\x00") if p]
            return sorted(set(items))
        fails.append(f"{root}: git ls-files failed -> {err.strip()}")
        return []

    rules = parse_gitignore_rules(root, strict=True) + list(extra_rules or ())
    skip_dirs = {".git", "__pycache__", "node_modules", ".venv", "venv"}
    found = []
    for item in root.rglob("*"):
        try:
            rel = item.relative_to(root)
        except ValueError:
            continue
        if any(part in skip_dirs for part in rel.parts):
            continue
        if not item.is_file():
            continue
        rel_posix = rel.as_posix()
        if matches_gitignore_rules(rel_posix, rules):
            continue
        found.append(rel_posix)
    return sorted(found)


def scan_repo_safety(root, rel_paths, as_warn=False, skip_paths=None):
    """Scan unignored files for forbidden secret files, secret tokens, and >25 MB binaries."""
    sink = warns if as_warn else fails
    skip = set(skip_paths or ())
    self_name = pathlib.PurePath(__file__).name
    for rel in rel_paths:
        if rel in skip:
            continue
        fp = root / rel
        if not fp.is_file():
            continue
        name = fp.name
        suffix = fp.suffix.lower()
        if is_forbidden_secret_file(name, suffix):
            sink.append(f"{rel}: forbidden secret/credential file exposed (unignored or tracked - 10_execution.md §5)")
            continue
        try:
            size = fp.stat().st_size
        except OSError as e:
            sink.append(f"{rel}: cannot stat file -> {e}")
            continue
        if size > MAX_UNIGNORED_BINARY_BYTES:
            mb = size / (1024 * 1024)
            sink.append(f"{rel}: oversized file ({mb:.1f} MB > 25 MB) exposed before git commit")
            continue
        if name == self_name or suffix in TEXT_SKIP_SUFFIXES or size > 2 * 1024 * 1024:
            continue
        text, _ = read_now(fp)
        for line_no, ln in enumerate(text.splitlines(), 1):
            for label, pattern in SECRET_PATTERNS:
                m = pattern.search(ln)
                if m:
                    preview = m.group(0)[:4] + "..."
                    sink.append(f"{rel}:{line_no}: possible {label} ({preview}) - remove secret (10_execution.md §5)")


def ensure_gitignore(root):
    """Create .gitignore if missing, or non-destructively append missing required rules."""
    gi = root / ".gitignore"
    if not gi.exists():
        gi.write_text(render_gitignore(), encoding="utf-8", newline="\n")
        return "created", list(REQUIRED_GITIGNORE_ENTRIES)
    text, decode_err = read_now(gi)
    if decode_err:
        raise ValueError(f".gitignore is not valid UTF-8 -> {decode_err}")
    existing = {ln.strip() for ln in text.splitlines() if ln.strip() and not ln.lstrip().startswith("#")}
    missing = [pat for pat in REQUIRED_GITIGNORE_ENTRIES if pat not in existing]
    if not missing:
        return "ok", []
    addition = "\n# Required v8.4 safety & scratch ignores (added by validate_pass.py --init)\n" + "\n".join(missing) + "\n"
    sep = "" if (not text or text.endswith("\n")) else "\n"
    gi.write_text(text + sep + addition, encoding="utf-8", newline="\n")
    return "updated", missing


def init_project(argv):
    """CLI handler for --init [path] [--prefix ...] [--tool ...] [--goal ...] [--minimal-handoff]."""
    args = list(argv)
    try:
        prefix_arg = _pop_opt(args, "--prefix")
        tool_arg = _pop_opt(args, "--tool", "antigravity")
        goal_arg = _pop_opt(args, "--goal")
        minimal_handoff = _pop_flag(args, "--minimal-handoff") or _pop_flag(args, "--minimal-board")
    except ValueError as e:
        print(f"FAIL: {e}")
        return 1

    target = pathlib.Path(args[0]).resolve() if args else pathlib.Path.cwd().resolve()
    target_existed = target.exists()
    if target_existed and not target.is_dir():
        print(f"FAIL: target path is not a directory: {target}")
        return 1

    project = infer_project_name(target)
    cfg = load_project_config(target) if target_existed else {}
    try:
        prefix = normalize_prefix(project, cfg=cfg, override=prefix_arg)
    except ValueError as e:
        print(f"FAIL: {e}")
        return 1

    # Check git access, N1 clean tree (existing repos), and safety BEFORE any write (M4).
    if target_existed:
        gi_existing = target / ".gitignore"
        if gi_existing.is_file():
            _, gi_err = read_now(gi_existing)
            if gi_err:
                fails.append(f".gitignore: not valid UTF-8 -> {gi_err}")
        git_status, git_detail = probe_git_access(target)
        if git_status == "blocked":
            print(f"FAIL: {target}: git repository inaccessible -> {git_detail}")
            return 1
        if git_status == "ok" and not minimal_handoff:
            rc_st, out_st, _ = run_git_checked(target, "status", "--porcelain")
            if rc_st == 0 and out_st.strip():
                n_dirty = len(out_st.strip().splitlines())
                fails.append(f"{target.name}: working tree has {n_dirty} uncommitted change(s) - commit or stash before --init (N1)")
        rel_files = list_unignored_files(
            target,
            git_ok=(git_status == "ok"),
            extra_rules=_required_gitignore_rule_tuples(),
        )
    else:
        git_status = "missing"
        rel_files = []

    tasks_rel = f"docs/{prefix}_tasks.md"
    if minimal_handoff:
        # Strictly scan .gitignore + tasks board; warn (do not block) on other unvetted files since we only stage those 2.
        safe_targets = [p for p in rel_files if p in (".gitignore", tasks_rel)]
        other_files = [p for p in rel_files if p not in (".gitignore", tasks_rel)]
        scan_repo_safety(target, safe_targets, as_warn=False)
        scan_repo_safety(target, other_files, as_warn=True)
    else:
        scan_repo_safety(target, rel_files, as_warn=False)

    if fails:
        print(f"Init aborted for {project} (prefix: {prefix}) before writing any files:")
        for w in warns:
            print(f"  WARN  {w}")
        for f in fails:
            print(f"  FAIL  {f}")
        print(f"\n{len(fails)} FAIL, {len(warns)} WARN")
        return 1

    try:
        target.mkdir(parents=True, exist_ok=True)
        gi_state, gi_added = ensure_gitignore(target)
    except (OSError, ValueError) as e:
        print(f"FAIL: {e}")
        return 1

    created = []
    if gi_state in ("created", "updated"):
        created.append(f".gitignore ({gi_state})")

    if git_status == "missing":
        rc, _, err = run_git_checked(target, "init", "-b", "main")
        if rc != 0:
            rc2, _, err2 = run_git_checked(target, "init")
            if rc2 != 0:
                print(f"FAIL: git init failed in {target} -> {(err or err2).strip()}")
                return 1
            run_git_checked(target, "symbolic-ref", "HEAD", "refs/heads/main")
        created.append(".git/ (main)")

    now_dt = dt.datetime.now()
    date_s = now_dt.strftime("%Y-%m-%d")
    dt_s = now_dt.strftime("%Y-%m-%d %H:%M")

    if minimal_handoff:
        (target / "docs").mkdir(exist_ok=True)
        t_path = target / tasks_rel
        if not t_path.exists():
            t_path.write_text(
                render_tasks(project, prefix, date_s, tool_arg, goal_arg, minimal=True),
                encoding="utf-8",
                newline="\n",
            )
            created.append(tasks_rel)
        rc, _, err = run_git_checked(target, "add", ".gitignore", tasks_rel)
        if rc != 0:
            print(f"FAIL: git add .gitignore {tasks_rel} failed -> {err.strip()}")
            return 1
        print(f"Minimal board checkpoint initialized for {project} (prefix: {prefix}).")
        print(f"Staged ONLY: .gitignore, {tasks_rel}")
    else:
        for d in STANDARD_DIRS:
            dp = target / d
            dp.mkdir(exist_ok=True)
            if d == "scratch" or (d != "docs" and not any(dp.iterdir())):
                gk = dp / ".gitkeep"
                if not gk.exists():
                    gk.write_bytes(b"")
                    created.append(f"{d}/.gitkeep")
        starters = [
            (f"docs/{prefix}_spec.md", render_spec(project, prefix, date_s, tool_arg, goal_arg)),
            (f"docs/{prefix}_tasks.md", render_tasks(project, prefix, date_s, tool_arg, goal_arg)),
        ]
        for rel, body in starters:
            fp = target / rel
            if not fp.exists():
                fp.write_text(body, encoding="utf-8", newline="\n")
                created.append(rel)
        print(f"Initialized scaffold for {project} (prefix: {prefix}).")

    if created:
        print("Created/updated: " + ", ".join(created))
    else:
        print("All scaffold files already present (nothing overwritten).")
    for w in warns:
        print(f"  WARN  {w}")
    print(f"\n0 FAIL, {len(warns)} WARN")
    return 0


def _is_git_worktree_pointer_file(path):
    """Return True when path is a root .git worktree pointer file starting with 'gitdir:'."""
    if path is None or path.name != ".git" or not path.is_file():
        return False
    try:
        return path.read_text(encoding="utf-8").lstrip().lower().startswith("gitdir:")
    except (OSError, UnicodeDecodeError):
        return False


def _is_allowed_root_file(name, prefix, cfg, root=None):
    if name == ".git" and root is not None and _is_git_worktree_pointer_file(pathlib.Path(root) / name):
        return True
    if name in ALLOWED_ROOT_FILE_EXACT:
        return True
    if prefix == "governance" and name in GOVERNANCE_ROOT_FILES:
        return True
    if name in set(cfg.get("allowed_root_files", [])):
        return True
    return any(fnmatch.fnmatch(name, pat) for pat in ALLOWED_ROOT_FILE_GLOBS)


def _is_git_ignored(root, rel_posix, git_ok, gi_rules):
    if git_ok:
        rc, _, _ = run_git_checked(root, "check-ignore", "-q", rel_posix)
        return rc == 0
    return matches_gitignore_rules(rel_posix, gi_rules)


def _detect_repo_profile(root, cfg):
    explicit = cfg.get("repo_type")
    if explicit in ("code", "doc-ops"):
        return explicit
    for fname in CODE_ROOT_FILES:
        if (root / fname).is_file():
            return "code"
    for d in CODE_DIRS:
        dp = root / d
        if dp.is_dir():
            for child in dp.rglob("*"):
                if (
                    child.is_file()
                    and child.name != ".gitkeep"
                    and "__pycache__" not in child.parts
                    and child.suffix.lower() in CODE_FILE_SUFFIXES
                ):
                    return "code"
    return "doc-ops"


def _detect_smoke_test(root, cfg):
    if cfg.get("smoke_test"):
        return str(cfg["smoke_test"])
    for td in ("tests", "test"):
        dp = root / td
        if dp.is_dir() and any(p.is_file() and p.name != "__init__.py" and p.name != ".gitkeep" for p in dp.rglob("*")):
            if any(p.suffix == ".py" for p in dp.rglob("*.py")):
                return f"python -m unittest discover -s {td}"
            return f"tests present in {td}/"
    if (root / "pytest.ini").is_file():
        return "pytest"
    pj = root / "package.json"
    if pj.is_file():
        try:
            data = json.loads(pj.read_text(encoding="utf-8"))
            test_cmd = (data.get("scripts") or {}).get("test", "")
            if test_cmd and "no test specified" not in test_cmd.lower():
                return f"npm test ({test_cmd})"
        except (OSError, json.JSONDecodeError):
            pass
    return None


def _check_relative_links(doc_path, root, text):
    rel_doc = doc_path.relative_to(root).as_posix()
    prose = strip_code(text)
    for line_no, ln in enumerate(prose.splitlines(), 1):
        for m in MD_LINK_RE.finditer(ln):
            raw_target = m.group(1).strip().strip("<>")
            if not raw_target or raw_target.startswith(SKIP_LINK_SCHEMES):
                continue
            clean = raw_target.split("#", 1)[0].split("?", 1)[0]
            if not clean:
                continue
            decoded = urllib.parse.unquote(clean)
            if not (doc_path.parent / clean).exists() and not (doc_path.parent / decoded).exists():
                fails.append(f"{rel_doc}:{line_no}: broken relative link -> {raw_target}")


def _check_docs_tree(root, prefix, cfg):
    docs = root / "docs"
    if not docs.is_dir():
        return

    allowed_topic_specs = set(cfg.get("allowed_topic_specs", []))
    artifact_re = re.compile(
        rf"^{re.escape(prefix)}(?:_([a-z0-9-]+))?_({'|'.join(ARTIFACT_TYPES)})\.md$"
    )
    mockup_re = re.compile(rf"^{re.escape(prefix)}_[a-z0-9-]+_mockup\.(html|svg|png)$")

    for child in sorted(docs.iterdir()):
        if child.is_dir():
            if child.name not in ("mockups", "assets", "archive"):
                fails.append(f"docs/{child.name}/: unexpected subdirectory inside docs/ (only docs/mockups/, docs/assets/, and docs/archive/ allowed)")
            continue
        if child.name == ".gitkeep":
            continue
        rel = f"docs/{child.name}"
        if child.suffix.lower() != ".md":
            fails.append(f"{rel}: non-Markdown file inside docs/ (move mockups to docs/mockups/, exports to ~/.gemini/documents/, or archive)")
            continue
        low = child.name.lower()
        if low in BANNED_DOC_NAMES:
            fails.append(f"{rel}: banned filename in docs/ (30_artifacts.md §1)")
            continue
        m = artifact_re.match(child.name)
        if not m:
            fails.append(f"{rel}: filename must match docs/{prefix}[_<topic>]_<type>.md (30_artifacts.md §1)")
            continue
        topic, doc_type = m.group(1), m.group(2)
        if doc_type in ("corrections", "decisions"):
            fails.append(f"{rel}: retired v7 continuity file in docs/ - merge into docs/{prefix}_handoff.md and git mv to docs/archive/")

        text, decode_err = read_now(child)
        if decode_err:
            fails.append(f"{rel}: not valid UTF-8 -> {decode_err}")
        if "\x00" in text:
            at = text.count("\n", 0, text.index("\x00")) + 1
            fails.append(f"{rel}: NUL byte(s) at line {at} (UTF-16 damage)")
        prose = strip_code(text)
        for mj in MOJIBAKE:
            if mj in text:
                fails.append(f"{rel}: mojibake marker {mj!r}")
        if TRUNCATED.search(prose):
            fails.append(f"{rel}: truncated mojibake sequence 'â€' outside code spans")
        unanswered = count_unanswered(text)
        if unanswered:
            warns.append(f"{rel}: {len(unanswered)} unanswered @me: comment(s) at line(s) {', '.join(map(str, unanswered[:10]))}")

        fm = parse_yaml_frontmatter(text)
        if fm is None:
            fails.append(f"{rel}: missing YAML frontmatter (30_artifacts.md §2)")
        else:
            for req_key in ("project", "type", "status", "version", "created", "updated", "tool", "r_id"):
                if not fm.get(req_key):
                    fails.append(f"{rel}: frontmatter missing required key {req_key!r} (30_artifacts.md §2)")
            if topic and not fm.get("topic"):
                fails.append(f"{rel}: frontmatter missing 'topic' for topic-scoped filename")
            if fm.get("project") and fm.get("project") != prefix:
                fails.append(f"{rel}: frontmatter project {fm['project']!r} != expected prefix {prefix!r}")
            if fm.get("type") and fm.get("type") != doc_type:
                fails.append(f"{rel}: frontmatter type {fm['type']!r} != filename type {doc_type!r}")
            st = fm.get("status", "")
            if st == "superseded":
                fails.append(f"{rel}: status is 'superseded' - git mv into docs/archive/")
            elif st and st not in ("active", "draft"):
                fails.append(f"{rel}: invalid frontmatter status {st!r}")
            for dk in ("created", "updated"):
                if fm.get(dk) and not DATE_RE.match(fm[dk]):
                    fails.append(f"{rel}: frontmatter {dk} {fm[dk]!r} must be YYYY-MM-DD")

        _check_relative_links(child, root, text)

    # Continuity trio & duplicate/phase singletons (Gaps #1 & #8)
    all_specs = sorted(p for p in docs.glob("*_spec.md") if p.is_file())
    all_handoffs = sorted(p for p in docs.glob("*_handoff.md") if p.is_file())
    all_tasks = sorted(p for p in docs.glob("*_tasks.md") if p.is_file())

    spec_path = docs / f"{prefix}_spec.md"
    if not spec_path.is_file():
        extra = f" (found: {', '.join(p.name for p in all_specs)})" if all_specs else ""
        fails.append(f"docs/{prefix}_spec.md: missing master Project Spec{extra}")
    else:
        stext, _ = read_now(spec_path)
        if TEMPLATE_PLACEHOLDER_RE.search(stext):
            fails.append(f"docs/{prefix}_spec.md: contains unfilled template placeholder (<describe...>)")
        if "## Changelog" not in stext:
            fails.append(f"docs/{prefix}_spec.md: missing '## Changelog' section (30_artifacts.md §3)")

    for sp in all_specs:
        if sp.name == f"{prefix}_spec.md":
            continue
        m_sp = artifact_re.match(sp.name)
        sp_topic = m_sp.group(1) if m_sp else sp.stem
        if sp_topic and PHASE_SPEC_TOPIC_RE.search(sp_topic):
            fails.append(f"docs/{sp.name}: phase/version spec in docs/ - merge into docs/{prefix}_spec.md and git mv to docs/archive/")
        elif sp.name not in allowed_topic_specs:
            warns.append(f"docs/{sp.name}: additional topic spec alongside docs/{prefix}_spec.md - confirm active subsystem spec or archive")

    tasks_path = docs / f"{prefix}_tasks.md"
    is_unified_board = False
    if not tasks_path.is_file():
        fails.append(f"docs/{prefix}_tasks.md: missing Project Board")
    else:
        ttext, _ = read_now(tasks_path)
        tfm = parse_yaml_frontmatter(ttext) or {}
        spec_ref = (tfm.get("spec") or "").strip()
        if not spec_ref or spec_ref.lower() == "none":
            fails.append(f"docs/{prefix}_tasks.md: frontmatter 'spec:' must link to an active spec/plan (not 'none')")
        else:
            ref_target = root / spec_ref
            if not ref_target.is_file():
                fails.append(f"docs/{prefix}_tasks.md: frontmatter 'spec: {spec_ref}' does not exist")
            elif pathlib.PurePosixPath(spec_ref.replace("\\", "/")).parts[:2] == ("docs", "archive"):
                fails.append(f"docs/{prefix}_tasks.md: frontmatter 'spec: {spec_ref}' points into docs/archive/")
        is_unified_board = any(h in ttext for h in ("## Status", "## Standing Decisions", "## Milestones"))
        if is_unified_board:
            for heading in ("## Status", "## Standing Decisions", "## Don't Repeat", "## Milestones", "## Parked Ideas"):
                if heading not in ttext:
                    fails.append(f"docs/{prefix}_tasks.md: missing required Unified Board heading {heading!r}")
        else:
            for heading in ("## Original Spec", "## Approved Mid-Build Additions", "## Parked Ideas"):
                if heading not in ttext:
                    fails.append(f"docs/{prefix}_tasks.md: missing required section heading {heading!r}")
    if len(all_tasks) > 1 or (len(all_tasks) == 1 and all_tasks[0].name != f"{prefix}_tasks.md"):
        fails.append(
            f"docs/: multiple or misnamed *_tasks.md boards ({', '.join(p.name for p in all_tasks)}) - "
            f"merge into docs/{prefix}_tasks.md and archive retired boards in docs/archive/"
        )

    handoff_path = docs / f"{prefix}_handoff.md"
    if handoff_path.is_file():
        if is_unified_board:
            warns.append(
                f"docs/{prefix}_handoff.md: legacy handoff file still in docs/ alongside Unified Project Board - git mv to docs/archive/ with status: superseded"
            )
        else:
            htext, _ = read_now(handoff_path)
            for req in HANDOFF_REQ_KEYS:
                if req not in htext:
                    fails.append(f"docs/{prefix}_handoff.md: missing required handoff section/key {req!r}")
            for line_no, ln in enumerate(htext.splitlines(), 1):
                if ln.lstrip().startswith("- "):
                    ln_prose = strip_code(ln)
                    prefix_col = ln_prose.split("|", 1)[0]
                    if "[superseded" in ln_prose.lower() or SUPERSEDED_WORD_RE.search(prefix_col):
                        if not SUPERSEDED_TAG_RE.search(ln_prose):
                            fails.append(
                                f"docs/{prefix}_handoff.md:{line_no}: superseded row must use '[SUPERSEDED by YYYY-MM-DD]' tag (30_artifacts.md §5)"
                            )
    if len(all_handoffs) > 1 or (len(all_handoffs) == 1 and all_handoffs[0].name != f"{prefix}_handoff.md"):
        fails.append(
            f"docs/: multiple or misnamed *_handoff.md files ({', '.join(p.name for p in all_handoffs)}) - "
            f"archive retired handoffs in docs/archive/"
        )

    # docs/mockups/ validation
    mockups = docs / "mockups"
    if mockups.is_dir():
        for item in sorted(mockups.rglob("*")):
            if not item.is_file() or item.name == ".gitkeep":
                continue
            rel = item.relative_to(root).as_posix()
            if item.parent != mockups or not mockup_re.match(item.name):
                fails.append(f"{rel}: mockup must match docs/mockups/{prefix}_<topic>_mockup.<html|svg|png>")
                continue
            if item.suffix.lower() == ".png":
                if not item.read_bytes().startswith(PNG_SIG):
                    fails.append(f"{rel}: invalid PNG header")
            else:
                mtext, derr = read_now(item)
                if derr:
                    fails.append(f"{rel}: not valid UTF-8 -> {derr}")
                if "\x00" in mtext:
                    fails.append(f"{rel}: contains NUL byte(s)")

    # docs/archive/ safety-only check (exempt from active naming/frontmatter/links)
    archive = docs / "archive"
    if archive.is_dir():
        for item in sorted(archive.rglob("*")):
            if not item.is_file() or item.name == ".gitkeep":
                continue
            rel = item.relative_to(root).as_posix()
            if is_forbidden_secret_file(item.name, item.suffix.lower()):
                fails.append(f"{rel}: forbidden secret/credential file in docs/archive/")
                continue
            if item.suffix.lower() in TEXT_SKIP_SUFFIXES:
                continue
            atext, derr = read_now(item)
            if derr:
                fails.append(f"{rel}: not valid UTF-8 -> {derr}")
            if "\x00" in atext:
                fails.append(f"{rel}: contains NUL byte(s)")
            if not derr and item.suffix.lower() == ".md":
                afm = parse_yaml_frontmatter(atext)
                if afm and afm.get("status") and afm.get("status") != "superseded":
                    warns.append(f"{rel}: archived doc has status {afm['status']!r} (expected 'superseded')")


def _check_scripts_and_python(root, prefix, cfg, git_ok, gi_rules):
    allowed_scripts = set(cfg.get("allowed_scripts", []))
    if prefix == "governance":
        allowed_scripts.add("deploy_LLM_contract.py")

    scripts_dir = root / "scripts"
    if scripts_dir.is_dir():
        for item in sorted(scripts_dir.iterdir()):
            if not item.is_file() or item.name in (".gitkeep", "__init__.py"):
                continue
            rel = f"scripts/{item.name}"
            if _is_git_ignored(root, rel, git_ok, gi_rules):
                continue
            suf = item.suffix.lower()
            if suf in (".py", ".ps1", ".sh"):
                if item.name not in allowed_scripts and not SCRIPT_NAME_RE.match(item.name):
                    fails.append(f"{rel}: script filename must be snake_case (40_workspace.md §4)")
                stext, derr = read_now(item)
                if derr:
                    fails.append(f"{rel}: not valid UTF-8 -> {derr}")
                    continue
                head = "\n".join(stext.splitlines()[:50])
                if not EXPECTS_HEADER_RE.search(head) or not WRITES_HEADER_RE.search(head):
                    fails.append(f"{rel}: header must document 'Expects:' and 'Writes:' in first 50 lines (40_workspace.md §4)")

    # Compile all non-ignored Python files across code & script folders in memory (zero .pyc writes)
    py_roots = ("scripts", "src", "hooks", "tests", "test", "server", "client")
    for folder in py_roots:
        dp = root / folder
        if not dp.is_dir():
            continue
        for pyf in sorted(dp.rglob("*.py")):
            if "__pycache__" in pyf.parts:
                continue
            rel = pyf.relative_to(root).as_posix()
            if _is_git_ignored(root, rel, git_ok, gi_rules):
                continue
            src, derr = read_now(pyf)
            if derr:
                fails.append(f"{rel}: not valid UTF-8 -> {derr}")
                continue
            try:
                compile(src, rel, "exec")
            except SyntaxError as e:
                fails.append(f"{rel}:{e.lineno or 1}: Python syntax error -> {e.msg}")


def check_project(argv):
    """CLI handler for --check-project [path] [--prefix ...] [--allow-dirty] [--allow-no-remote] [--run-smoke]."""
    args = list(argv)
    try:
        prefix_arg = _pop_opt(args, "--prefix")
        allow_dirty = _pop_flag(args, "--allow-dirty")
        allow_no_remote = _pop_flag(args, "--allow-no-remote")
        run_smoke = _pop_flag(args, "--run-smoke")
    except ValueError as e:
        print(f"FAIL: {e}")
        return 1

    target = pathlib.Path(args[0]).resolve() if args else pathlib.Path.cwd().resolve()
    try:
        if not target.is_dir():
            print(f"FAIL: target path is not a directory: {target}")
            return 1
        root_entries = list(target.iterdir())
    except OSError as e:
        print(f"FAIL: cannot access target directory {target} (sandbox/permission error) -> {e}")
        return 1

    project = infer_project_name(target)
    cfg = load_project_config(target)
    try:
        prefix = normalize_prefix(project, cfg=cfg, override=prefix_arg)
    except ValueError as e:
        print(f"FAIL: {e}")
        return 1

    # 1. Loud .git/ accessibility check (Gap #11)
    git_status, git_detail = probe_git_access(target)
    if git_status == "blocked":
        print(f"Project check: {project} (prefix: {prefix})")
        print(f"  FAIL  {target}: git repository inaccessible or blocked (sandbox/permission error) -> {git_detail}")
        print("\n1 FAIL, 0 WARN")
        return 1

    git_ok = git_status == "ok"
    if not git_ok:
        fails.append(f"{target.name}: not a git repository (.git missing - N1)")
    else:
        rc_head, _, _ = run_git_checked(target, "rev-parse", "--verify", "HEAD")
        if rc_head != 0:
            fails.append(f"{target.name}: git repository has no commits (HEAD missing)")
        rc_st, out_st, _ = run_git_checked(target, "status", "--porcelain")
        if rc_st == 0 and out_st.strip():
            n_dirty = len(out_st.strip().splitlines())
            msg = f"{target.name}: working tree has {n_dirty} uncommitted change(s) (N1)"
            (warns if allow_dirty else fails).append(msg)
        rc_rem, out_rem, _ = run_git_checked(target, "remote", "get-url", "origin")
        if rc_rem != 0 or not out_rem.strip():
            msg = f"{target.name}: no 'origin' git remote configured (60_multi-agent.md §7)"
            (warns if allow_no_remote else fails).append(msg)

    # 2. Complete .gitignore & repo-wide secret/binary scan (Gap #5)
    gi_path = target / ".gitignore"
    gi_rules = parse_gitignore_rules(target)
    if not gi_path.is_file():
        fails.append(".gitignore: missing required .gitignore (40_workspace.md §1)")
    else:
        gi_text, gi_err = read_now(gi_path)
        if gi_err:
            fails.append(f".gitignore: not valid UTF-8 -> {gi_err}")
        entries = {ln.strip() for ln in gi_text.splitlines() if ln.strip() and not ln.lstrip().startswith("#")}
        missing_gi = [p for p in REQUIRED_GITIGNORE_ENTRIES if p not in entries]
        if missing_gi:
            fails.append(f".gitignore: missing required pattern(s): {', '.join(missing_gi)}")

    unignored = list_unignored_files(target, git_ok=git_ok)
    scan_repo_safety(target, unignored, as_warn=False)

    # 3. 5 standard folders & root hygiene (Gaps #2 & #9)
    for d in STANDARD_DIRS:
        dp = target / d
        if not dp.is_dir():
            fails.append(f"{d}/: missing required standard folder (40_workspace.md §1)")
            continue
        if d == "scratch":
            if not (dp / ".gitkeep").is_file():
                fails.append("scratch/.gitkeep: missing required .gitkeep")
        elif d != "docs":
            non_ignored = [
                p for p in dp.iterdir()
                if p.name != "__pycache__" and not _is_git_ignored(target, f"{d}/{p.name}", git_ok, gi_rules)
            ]
            if not non_ignored:
                fails.append(f"{d}/.gitkeep: empty standard folder missing .gitkeep (60_multi-agent.md §7)")

    allowed_dirs = set(ALLOWED_ROOT_DIRS) | set(cfg.get("allowed_root_dirs", []))
    if prefix == "governance":
        allowed_dirs |= GOVERNANCE_ROOT_DIRS

    for entry in sorted(root_entries, key=lambda p: p.name):
        name = entry.name
        if entry.is_dir():
            if name in allowed_dirs or _is_git_ignored(target, name, git_ok, gi_rules):
                continue
            fails.append(f"{name}/: stray root directory (move docs to docs/ or docs/archive/, code to src/, scripts to scripts/, data to data/)")
        else:
            if _is_git_ignored(target, name, git_ok, gi_rules):
                continue
            if name.lower() == "backlog.md":
                fails.append(f"backlog.md: legacy root backlog present - migrate open items to docs/{prefix}_tasks.md (Parked Ideas) and git mv to docs/archive/backlog.md")
            elif not _is_allowed_root_file(name, prefix, cfg, root=target):
                fails.append(f"{name}: stray root file (belongs in docs/, scripts/, src/, data/, or docs/archive/)")

    # 4. docs/ continuity trio, naming, frontmatter, links, mockups, archive (Gaps #1, #2, #3, #8, #9)
    _check_docs_tree(target, prefix, cfg)

    # 5. scripts/ hygiene, Python syntax, & Code vs. Doc/Ops repo profile (Gaps #7 & #10)
    _check_scripts_and_python(target, prefix, cfg, git_ok, gi_rules)
    profile = _detect_repo_profile(target, cfg)
    smoke_cmd = _detect_smoke_test(target, cfg)
    if profile == "code":
        if not smoke_cmd:
            warns.append("code repo has no discoverable test suite or validate_pass.json 'smoke_test'")
        elif run_smoke:
            if cfg.get("smoke_test"):
                cmd_parts = shlex.split(str(cfg["smoke_test"]))
            elif (target / "tests").is_dir() and any((target / "tests").rglob("*.py")):
                cmd_parts = [sys.executable, "-m", "unittest", "discover", "-s", "tests"]
            elif (target / "test").is_dir() and any((target / "test").rglob("*.py")):
                cmd_parts = [sys.executable, "-m", "unittest", "discover", "-s", "test"]
            else:
                cmd_parts = None
            if cmd_parts:
                try:
                    proc = subprocess.run(cmd_parts, cwd=str(target), capture_output=True, text=True, timeout=60)
                    if proc.returncode != 0:
                        detail = (proc.stderr or proc.stdout).strip().splitlines()[-1:] or [f"exit {proc.returncode}"]
                        fails.append(f"smoke test failed ({' '.join(cmd_parts)}): {detail[0]}")
                except (OSError, subprocess.SubprocessError) as e:
                    fails.append(f"smoke test error ({' '.join(cmd_parts)}): {e}")
            else:
                warns.append(
                    f"smoke test not auto-run for '{smoke_cmd}' - run manually or configure validate_pass.json 'smoke_test'"
                )

    smoke_note = f", smoke: {smoke_cmd}" if (profile == "code" and smoke_cmd) else ""
    print(f"Project check: {project} (prefix: {prefix}, profile: {profile}{smoke_note})")
    for w in warns:
        print(f"  WARN  {w}")
    for f in fails:
        print(f"  FAIL  {f}")
    print(f"\n{len(fails)} FAIL, {len(warns)} WARN")
    return 1 if fails else 0


def _normalize_ws(text):
    return " ".join(text.split())


TASK_ID_PREFIX_RE = re.compile(
    r"^(?:`[^`]+`\s*)?(?:[TA]\d+\b(?:\s*\[[^\]]*\])?\s*(?:[·:—–-]\s*)?)",
    re.I,
)


def _clean_task_body(raw_text):
    cleaned = raw_text.replace("**", "").replace("`", "")
    return _normalize_ws(cleaned)


def _extract_open_task_items(text):
    """Return list of (raw_item, match_key) for open [ ] / [~] checklist items."""
    items = []
    for ln in text.splitlines():
        m = CHECK_ITEM.match(ln)
        if not m:
            continue
        state, raw_body = m.group(1).lower(), m.group(2).strip()
        if state not in (" ", "~") or raw_body.startswith("*("):
            continue
        cleaned = _clean_task_body(raw_body)
        stripped = TASK_ID_PREFIX_RE.sub("", cleaned).strip()
        key = stripped if len(stripped) >= 4 else cleaned
        if key:
            items.append((raw_body, key))
    return items


def _strip_fenced(text):
    """Strip fenced code blocks while keeping inline code intact."""
    out = []
    fenced = False
    for ln in text.splitlines():
        if ln.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if not fenced:
            out.append(ln)
    return "\n".join(out)


def _extract_backlog_bullets(text):
    items = []
    for ln in _strip_fenced(text).splitlines():
        s = ln.strip()
        if re.match(r"^[-*]\s+\S", s):
            body = re.sub(r"^[-*]\s+", "", s).strip()
            if body and not body.startswith("*(") and not body.startswith("[YYYY-MM-DD]"):
                items.append(body)
    return items


def _extract_archived_open_items(text):
    """Return (open_table_rows, bare_checkboxes) outside fenced code blocks."""
    open_rows = []
    checkboxes = []
    unfenced = _strip_fenced(text)
    for ln in unfenced.splitlines():
        s = ln.strip()
        if s.startswith("|") and s.endswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if len(cells) >= 2 and not all(re.match(r"^:?-+:?$", c) for c in cells if c):
                if any(c.lower() == "open" for c in cells[1:]):
                    row_id = cells[0].strip("*` ").strip()
                    if row_id:
                        open_rows.append(row_id)
    for raw_item, match_key in _extract_open_task_items(unfenced):
        checkboxes.append((raw_item, match_key))
    return open_rows, checkboxes


def _extract_decision_rows(text, filename):
    """Extract bullet entries from Locked Decisions / Corrections sections (or full retired corrections/decisions docs)."""
    rows = []
    low = filename.lower()
    whole_doc = low.endswith("_corrections.md") or low.endswith("_decisions.md")
    section = "all" if whole_doc else None
    for ln in text.splitlines():
        s = ln.strip()
        if not whole_doc:
            if s.startswith("## Locked Decisions"):
                section = "decisions"
                continue
            if s.startswith("## Corrections"):
                section = "corrections"
                continue
            if s.startswith("## "):
                section = None
                continue
        if section and re.match(r"^[-*]\s+\S", s):
            body = re.sub(r"^[-*]\s+", "", s).strip()
            if body and not body.startswith("*("):
                rows.append(body)
    return rows


def _strip_superseded_tag(row_text):
    return _normalize_ws(SUPERSEDED_TAG_RE.sub("", row_text))


def _extract_section_text(text, heading):
    lines = text.splitlines()
    start = None
    for idx, ln in enumerate(lines):
        if ln.strip().lower() == heading.lower():
            start = idx + 1
            break
    if start is None:
        return None
    out = []
    for ln in lines[start:]:
        if ln.strip().startswith("## "):
            break
        out.append(ln)
    return "\n".join(out)


def inventory_project(argv):
    """CLI handler for --inventory [path] [--prefix ...] (read-only upgrade manifest)."""
    args = list(argv)
    try:
        prefix_arg = _pop_opt(args, "--prefix")
    except ValueError as e:
        print(f"FAIL: {e}")
        return 1

    target = pathlib.Path(args[0]).resolve() if args else pathlib.Path.cwd().resolve()
    if not target.is_dir():
        print(f"FAIL: target path is not a directory: {target}")
        return 1

    project = infer_project_name(target)
    cfg = load_project_config(target)
    try:
        prefix = normalize_prefix(project, cfg=cfg, override=prefix_arg)
    except ValueError as e:
        print(f"FAIL: {e}")
        return 1

    git_status, git_detail = probe_git_access(target)
    if git_status == "blocked":
        print(f"FAIL: {target}: git repository inaccessible or blocked -> {git_detail}")
        return 1

    git_ok = git_status == "ok"
    head_hash = "(no git)"
    remote_url = "(none)"
    if git_ok:
        rc_h, out_h, _ = run_git_checked(target, "rev-parse", "--short", "HEAD")
        head_hash = out_h.strip() if rc_h == 0 and out_h.strip() else "(no commits)"
        rc_r, out_r, _ = run_git_checked(target, "remote", "get-url", "origin")
        remote_url = out_r.strip() if rc_r == 0 and out_r.strip() else "(none)"

    profile = _detect_repo_profile(target, cfg)
    smoke_cmd = _detect_smoke_test(target, cfg) or "(none)"
    gi_rules = parse_gitignore_rules(target)
    unignored = list_unignored_files(target, git_ok=git_ok)

    backlog_items = 0
    decision_rows = 0
    open_task_items = 0
    manifest = []
    artifact_re = re.compile(rf"^{re.escape(prefix)}(?:_([a-z0-9-]+))?_({'|'.join(ARTIFACT_TYPES)})\.md$")

    for rel in unignored:
        p = target / rel
        if not p.is_file():
            continue
        parts = pathlib.PurePosixPath(rel).parts
        top = parts[0]
        name = parts[-1]
        low = name.lower()

        if rel.lower() == "backlog.md":
            text, _ = read_now(p)
            cnt = len(_extract_backlog_bullets(text))
            backlog_items += cnt
            manifest.append((rel, f"legacy-backlog ({cnt} items)", f"migrate into docs/{prefix}_tasks.md (Parked Ideas) & git mv to docs/archive/backlog.md"))
        elif top == "docs" and len(parts) == 2 and name.endswith(".md"):
            text, _ = read_now(p)
            if low.endswith(("_handoff.md", "_corrections.md", "_decisions.md")):
                cnt = len(_extract_decision_rows(text, name))
                decision_rows += cnt
            open_cnt = 0
            if low.endswith("_tasks.md"):
                open_cnt = len(_extract_open_task_items(text))
                open_task_items += open_cnt
            m = artifact_re.match(name)
            if low in BANNED_DOC_NAMES or not m:
                manifest.append((rel, "non-conforming-doc", f"read & rename/normalize under docs/{prefix}_<topic>_<type>.md or archive"))
            else:
                topic, dtype = m.group(1), m.group(2)
                if dtype in ("corrections", "decisions"):
                    manifest.append((rel, "retired-v7-continuity", f"merge rows into docs/{prefix}_handoff.md & git mv to docs/archive/"))
                elif dtype == "handoff" and name != f"{prefix}_handoff.md":
                    manifest.append((rel, "extra-handoff", f"merge decisions into docs/{prefix}_handoff.md & git mv to docs/archive/"))
                elif dtype == "tasks" and name != f"{prefix}_tasks.md":
                    manifest.append((rel, f"extra-tasks ({open_cnt} open)", f"merge board tickets into docs/{prefix}_tasks.md or reclassify checklist to _notes.md"))
                elif dtype == "spec" and name != f"{prefix}_spec.md":
                    cat = "phase-spec" if (topic and PHASE_SPEC_TOPIC_RE.search(topic)) else "topic-spec"
                    manifest.append((rel, cat, f"fold into docs/{prefix}_spec.md (## Sources) & git mv to docs/archive/ (or keep active subsystem)"))
                else:
                    fm = parse_yaml_frontmatter(text)
                    if fm is None:
                        manifest.append((rel, "missing-yaml", "add v8.4.3 YAML frontmatter"))
                    elif fm.get("status") == "superseded":
                        manifest.append((rel, "superseded-doc", "confirm folded into spec/handoff & git mv to docs/archive/"))
        elif top == "docs" and len(parts) == 2 and name != ".gitkeep":
            manifest.append((rel, "non-md-in-docs", "move to docs/mockups/, docs/assets/, docs/archive/, or ~/.gemini/documents/"))
        elif top == "scripts" and len(parts) == 2 and p.suffix.lower() in (".py", ".ps1", ".sh"):
            text, _ = read_now(p)
            head = "\n".join(text.splitlines()[:50])
            needs = []
            if name != "deploy_LLM_contract.py" and not SCRIPT_NAME_RE.match(name):
                needs.append("rename snake_case")
            if not EXPECTS_HEADER_RE.search(head) or not WRITES_HEADER_RE.search(head):
                needs.append("add Expects:/Writes: header")
            if needs:
                manifest.append((rel, "script-hygiene", " & ".join(needs)))
        elif len(parts) == 1:
            if not _is_allowed_root_file(name, prefix, cfg, root=target) and not _is_git_ignored(target, name, git_ok, gi_rules):
                manifest.append((rel, "stray-root-file", "move to docs/, scripts/, src/, data/, or docs/archive/"))
        elif top not in (set(ALLOWED_ROOT_DIRS) | set(cfg.get("allowed_root_dirs", [])) | (GOVERNANCE_ROOT_DIRS if prefix == "governance" else set())):
            if not _is_git_ignored(target, top, git_ok, gi_rules):
                manifest.append((rel, "stray-root-dir-file", f"relocate from {top}/ into docs/, src/, scripts/, data/, or docs/archive/"))

    print(f"Upgrade inventory: {project} (prefix: {prefix}, profile: {profile}, head: {head_hash}, remote: {remote_url}, smoke: {smoke_cmd})")
    print(f"Totals: {len(unignored)} unignored file(s) | {backlog_items} backlog item(s) | {decision_rows} decision/correction row(s) | {open_task_items} open task(s) | {len(manifest)} action item(s)")
    if manifest:
        print("\nPath | Category | Proposed Action")
        print("--- | --- | ---")
        for rel, cat, act in manifest:
            print(f"{rel} | {cat} | {act}")
    else:
        print("No legacy action items detected.")
    return 0


def check_upgrade(argv):
    """CLI handler for --check-upgrade <baseline-commit> [path] [--prefix ...] (zero-loss upgrade proof)."""
    args = list(argv)
    try:
        prefix_arg = _pop_opt(args, "--prefix")
    except ValueError as e:
        print(f"FAIL: {e}")
        return 1

    if not args:
        print("FAIL: --check-upgrade requires <baseline-commit> [path]")
        return 1
    baseline_ref = args[0]
    target = pathlib.Path(args[1]).resolve() if len(args) > 1 else pathlib.Path.cwd().resolve()
    if not target.is_dir():
        print(f"FAIL: target path is not a directory: {target}")
        return 1

    project = infer_project_name(target)
    cfg = load_project_config(target)
    try:
        prefix = normalize_prefix(project, cfg=cfg, override=prefix_arg)
    except ValueError as e:
        print(f"FAIL: {e}")
        return 1

    git_status, git_detail = probe_git_access(target)
    if git_status != "ok":
        print(f"FAIL: {target}: git repository required for --check-upgrade ({git_detail or 'missing .git'})")
        return 1

    rc_ref, out_ref, err_ref = run_git_checked(target, "rev-parse", "--verify", f"{baseline_ref}^{{commit}}")
    if rc_ref != 0:
        print(f"FAIL: invalid baseline commit {baseline_ref!r} -> {err_ref.strip()}")
        return 1
    baseline_sha = out_ref.strip()[:7]

    # 1. Spec & ## Sources check
    spec_path = target / "docs" / f"{prefix}_spec.md"
    sources_text = ""
    if not spec_path.is_file():
        fails.append(f"docs/{prefix}_spec.md: missing master Project Spec")
    else:
        stext, _ = read_now(spec_path)
        sec = _extract_section_text(stext, "## Sources")
        if sec is None or not any(re.match(r"^\s*[-*]\s+\S", ln) for ln in sec.splitlines()):
            fails.append(f"docs/{prefix}_spec.md: missing '## Sources' section with bullet citations")
        else:
            sources_text = sec

    handoff_path = target / "docs" / f"{prefix}_handoff.md"
    handoff_norm = ""
    handoff_raw = ""
    if handoff_path.is_file():
        handoff_raw, _ = read_now(handoff_path)
        handoff_norm = _strip_superseded_tag(handoff_raw)

    tasks_path = target / "docs" / f"{prefix}_tasks.md"
    ttext = ""
    tasks_norm = ""
    tasks_clean = ""
    if tasks_path.is_file():
        ttext, _ = read_now(tasks_path)
        tasks_norm = _normalize_ws(ttext)
        tasks_clean = _clean_task_body(ttext)

    # 2. Baseline file accountability & archive provenance
    rc_ls, out_ls, err_ls = run_git_checked(target, "ls-tree", "-r", "-z", "--name-only", baseline_ref)
    if rc_ls != 0:
        print(f"FAIL: git ls-tree failed -> {err_ls.strip()}")
        return 1
    base_files = [p for p in out_ls.split("\x00") if p]

    rc_mv, out_mv, _ = run_git_checked(target, "diff", "--find-renames=20%", "--name-status", baseline_ref)
    renamed_map = {}
    if rc_mv == 0:
        for ln in out_mv.splitlines():
            cols = ln.split("\t")
            if len(cols) >= 3 and cols[0].startswith("R"):
                renamed_map[cols[1]] = cols[2]

    for rel in base_files:
        name = pathlib.PurePosixPath(rel).name
        if (target / rel).exists():
            continue
        moved_to = renamed_map.get(rel)
        if not moved_to and (target / "docs" / "archive" / name).exists():
            moved_to = f"docs/archive/{name}"
        cited = (rel in sources_text) or (name in sources_text) or (rel in handoff_raw) or (name in handoff_raw)
        if moved_to and (target / moved_to).exists():
            is_newly_archived_md = (
                moved_to.startswith("docs/archive/")
                and not rel.startswith("docs/archive/")
                and rel.lower().endswith(".md")
            )
            if is_newly_archived_md and not cited:
                fails.append(
                    f"{rel}: archived to {moved_to} without citation in docs/{prefix}_spec.md (## Sources) or docs/{prefix}_handoff.md"
                )
        else:
            fails.append(
                f"{rel}: baseline file was deleted instead of preserved, renamed, or moved to docs/archive/ (N3)"
            )

    # 3. Backlog zero-loss check
    backlog_checked = 0
    for rel in base_files:
        if rel.lower() == "backlog.md":
            rc_b, out_b, _ = run_git_checked(target, "show", f"{baseline_ref}:{rel}")
            if rc_b == 0:
                for item in _extract_backlog_bullets(out_b):
                    backlog_checked += 1
                    if _normalize_ws(item) not in tasks_norm:
                        fails.append(f"backlog item missing from docs/{prefix}_tasks.md -> {item[:80]}")

    # 4. Decisions & corrections zero-loss check (passes if preserved in active handoff, Unified Board, or archived verbatim & cited in ## Sources)
    rows_checked = 0
    for rel in base_files:
        low = rel.lower()
        if low.startswith("docs/") and low.endswith(("_handoff.md", "_corrections.md", "_decisions.md")):
            archived_copy = target / "docs" / "archive" / pathlib.PurePosixPath(rel).name
            if archived_copy.is_file() and (rel in sources_text or pathlib.PurePosixPath(rel).name in sources_text):
                continue
            rc_d, out_d, _ = run_git_checked(target, "show", f"{baseline_ref}:{rel}")
            if rc_d == 0:
                combined_norm = handoff_norm + "\n" + tasks_norm
                for row in _extract_decision_rows(out_d, pathlib.PurePosixPath(rel).name):
                    rows_checked += 1
                    core = _strip_superseded_tag(row)
                    if core and core not in combined_norm:
                        fails.append(f"decision/correction row from {rel} missing in docs/{prefix}_tasks.md or docs/{prefix}_handoff.md -> {row[:80]}")

    # 5. Open tasks zero-loss check across all baseline *_tasks.md files
    open_tasks_checked = 0
    for rel in base_files:
        low = rel.lower()
        if low.startswith("docs/") and not low.startswith("docs/archive/") and low.endswith("_tasks.md"):
            rc_t, out_t, _ = run_git_checked(target, "show", f"{baseline_ref}:{rel}")
            if rc_t != 0:
                continue
            dest_clean = tasks_clean
            moved_to = renamed_map.get(rel)
            if moved_to and not moved_to.startswith("docs/archive/") and (target / moved_to).is_file():
                m_text, _ = read_now(target / moved_to)
                dest_clean = tasks_clean + "\n" + _clean_task_body(m_text)
            for raw_item, match_key in _extract_open_task_items(out_t):
                open_tasks_checked += 1
                if match_key not in dest_clean:
                    fails.append(
                        f"open task from {rel} missing from docs/{prefix}_tasks.md -> {raw_item[:80]}"
                    )

    # 6. Open items inside docs/archive/*.md (including pre-baseline archived docs)
    archive_dir = target / "docs" / "archive"
    if archive_dir.is_dir():
        for arch_doc in sorted(archive_dir.glob("*.md")):
            atext, derr = read_now(arch_doc)
            if derr:
                continue
            arch_rel = arch_doc.relative_to(target).as_posix()
            open_rows, checkboxes = _extract_archived_open_items(atext)
            for row_id in open_rows:
                open_tasks_checked += 1
                if not re.search(rf"(?<![A-Za-z0-9_]){re.escape(row_id)}(?![A-Za-z0-9_])", ttext, re.I):
                    fails.append(
                        f"archived open row {row_id!r} from {arch_rel} missing from docs/{prefix}_tasks.md"
                    )
            for raw_item, match_key in checkboxes:
                if match_key not in tasks_clean:
                    warns.append(
                        f"archived unchecked item in {arch_rel} not found in docs/{prefix}_tasks.md -> {raw_item[:80]}"
                    )

    print(
        f"Upgrade proof ({project}, baseline {baseline_sha}): "
        f"{len(base_files)} baseline file(s), {backlog_checked} backlog item(s), "
        f"{open_tasks_checked} open task(s), {rows_checked} decision/correction row(s)."
    )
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
    if "--print-template" in argv:
        idx = argv.index("--print-template")
        return print_templates(argv[:idx] + argv[idx + 1:])
    if "--init" in argv:
        idx = argv.index("--init")
        return init_project(argv[:idx] + argv[idx + 1:])
    if "--check-project" in argv:
        idx = argv.index("--check-project")
        return check_project(argv[:idx] + argv[idx + 1:])
    if "--inventory" in argv:
        idx = argv.index("--inventory")
        return inventory_project(argv[:idx] + argv[idx + 1:])
    if "--check-upgrade" in argv:
        idx = argv.index("--check-upgrade")
        return check_upgrade(argv[:idx] + argv[idx + 1:])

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
