#!/usr/bin/env python3
"""
compaction_guard.py - Antigravity PreInvocation hook for agent-governance.

Checks the live transcript.jsonl byte size before each model call and injects
an early warning once at WARN_BYTES (~350 KB) and once at CRIT_BYTES (~550 KB)
so the user can finish the current ticket, run /handoff, and open a fresh chat
before compaction degrades quality. Zero external dependencies (Python stdlib).
"""

import json
import os
import pathlib
import re
import sys
import tempfile

WARN_BYTES = 350_000
CRIT_BYTES = 550_000


def state_file_for(conversation_id):
    safe = re.sub(r"[^a-zA-Z0-9_-]", "_", conversation_id or "default")
    return pathlib.Path(tempfile.gettempdir()) / f"agy_compaction_guard_{safe}.txt"


def read_last_level(path):
    try:
        return path.read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def write_last_level(path, level):
    try:
        path.write_text(level, encoding="utf-8")
    except OSError:
        pass


def check_payload(payload, state_dir=None):
    transcript = payload.get("transcriptPath") or ""
    if not transcript or not os.path.isfile(transcript):
        return {}

    try:
        size = os.path.getsize(transcript)
    except OSError:
        return {}

    if size >= CRIT_BYTES:
        level = "crit"
    elif size >= WARN_BYTES:
        level = "warn"
    else:
        return {}

    conv_id = payload.get("conversationId") or "default"
    if state_dir is not None:
        safe = re.sub(r"[^a-zA-Z0-9_-]", "_", conv_id)
        sf = pathlib.Path(state_dir) / f"agy_compaction_guard_{safe}.txt"
    else:
        sf = state_file_for(conv_id)

    prev = read_last_level(sf)
    if prev == "crit" or (prev == "warn" and level == "warn"):
        return {}

    write_last_level(sf, level)
    kb = size // 1024
    if level == "crit":
        msg = (
            f"[Compaction Guard — CRITICAL] This chat transcript is ~{kb} KB and very close to "
            "compaction. Tell the user at the end of this reply to wrap up the current ticket, "
            "run /handoff now, and continue in a fresh chat."
        )
    else:
        msg = (
            f"[Compaction Guard — Heads-Up] This chat transcript is ~{kb} KB (nearing the smart-zone "
            "limit). Remind the user at the end of this reply to finish this ticket, run /handoff, "
            "and open a fresh chat before compaction kicks in."
        )

    return {"injectSteps": [{"systemMessage": {"systemMessage": msg}}]}


def main():
    raw = sys.stdin.read().strip()
    try:
        payload = json.loads(raw) if raw else {}
    except json.JSONDecodeError:
        payload = {}

    out = check_payload(payload)
    sys.stdout.write(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
