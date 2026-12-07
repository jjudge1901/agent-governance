import json
import pathlib
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "hooks"))

import compaction_guard  # noqa: E402
import session_start  # noqa: E402


class HooksTests(unittest.TestCase):
    def test_session_start_filters_superseded_and_caps_at_10(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = pathlib.Path(tmp) / "switchboard"
            (repo / ".git").mkdir(parents=True)
            docs = repo / "docs"
            docs.mkdir()

            decision_lines = [
                f"- [2026-11-{i:02d}] | R{i} | Active decision {i} | Ruled out {i}"
                for i in range(1, 14)
            ]
            # Mark decision 12 as superseded; it should be excluded
            decision_lines[11] = (
                "- [2026-11-12] [SUPERSEDED by 2026-12-01] | R12 | Old decision 12 | Ruled out 12"
            )
            handoff_text = (
                "## Current State — R14 · 2026-12-04 12:00 · antigravity\n"
                "Goal: Test project\n"
                "Next step: T1\n\n"
                "## Locked Decisions\n"
                + "\n".join(decision_lines)
                + "\n\n## Corrections\n"
                "- [2026-11-01] | R1 | Mistake 1 | Fix 1 | N4\n"
            )
            (docs / "switchboard_handoff.md").write_text(handoff_text, encoding="utf-8")
            (docs / "switchboard_tasks.md").write_text(
                "---\nproject: switchboard\ntype: tasks\n---\n\n# Ticket Board\n| T1 | Spec | Build DB | [ ] |\n",
                encoding="utf-8",
            )

            msg = session_start.build_message({"workspacePaths": [str(repo)]})
            self.assertIn("Active project detected: `switchboard`", msg)
            self.assertIn("Quick chat, or continue working in `switchboard`?", msg)
            self.assertNotIn("Old decision 12", msg)
            self.assertNotIn("Active decision 1 ", msg)
            self.assertNotIn("Active decision 2 ", msg)
            self.assertIn("Active decision 3", msg)
            self.assertIn("Active decision 13", msg)
            self.assertIn("Active Ticket Board (`switchboard_tasks.md`)", msg)
            self.assertIn("| T1 | Spec | Build DB | [ ] |", msg)

    def test_session_start_infers_worktree_project_name(self):
        p = pathlib.Path("C:/Users/example/.gemini/antigravity/worktrees/agent-governance/my-branch")
        self.assertEqual(session_start.infer_project_name(p), "agent-governance")

    def test_session_start_outside_project_prompts_intake(self):
        with tempfile.TemporaryDirectory() as tmp:
            msg = session_start.build_message({"workspacePaths": [tmp]})
            self.assertIn("No project folder detected", msg)

    def test_compaction_guard_warns_once_per_threshold(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)
            transcript = tmp_path / "transcript.jsonl"

            # Below threshold -> silent
            transcript.write_bytes(b"x" * 1000)
            payload = {"transcriptPath": str(transcript), "conversationId": "conv-1"}
            self.assertEqual(compaction_guard.check_payload(payload, state_dir=tmp_path), {})

            # At warning threshold -> warns once, then silent on repeat
            transcript.write_bytes(b"x" * (compaction_guard.WARN_BYTES + 10))
            res1 = compaction_guard.check_payload(payload, state_dir=tmp_path)
            self.assertIn("injectSteps", res1)
            self.assertIn("Heads-Up", res1["injectSteps"][0]["systemMessage"]["systemMessage"])
            self.assertEqual(compaction_guard.check_payload(payload, state_dir=tmp_path), {})

            # At critical threshold -> warns once, then silent on repeat
            transcript.write_bytes(b"x" * (compaction_guard.CRIT_BYTES + 10))
            res2 = compaction_guard.check_payload(payload, state_dir=tmp_path)
            self.assertIn("injectSteps", res2)
            self.assertIn("CRITICAL", res2["injectSteps"][0]["systemMessage"]["systemMessage"])
            self.assertEqual(compaction_guard.check_payload(payload, state_dir=tmp_path), {})

    def test_hooks_json_is_valid(self):
        data = json.loads((ROOT / "hooks" / "hooks.json").read_text(encoding="utf-8"))
        self.assertIn("agent-governance-session-start", data)
        self.assertIn("agent-governance-compaction-guard", data)

    def test_session_start_normalizes_prefixes_and_runs_fast_continuity_check(self):
        self.assertEqual(session_start.normalize_prefix("MS Office 365"), "msoffice365")
        self.assertEqual(session_start.normalize_prefix("NVX"), "nvx")
        self.assertEqual(session_start.normalize_prefix("party_game"), "partygame")
        self.assertEqual(session_start.normalize_prefix("resume builder"), "resumebuilder")
        self.assertEqual(session_start.normalize_prefix("agent-governance"), "governance")

        with tempfile.TemporaryDirectory() as tmp:
            repo = pathlib.Path(tmp) / "MS Office 365"
            (repo / ".git").mkdir(parents=True)
            docs = repo / "docs"
            docs.mkdir()
            (docs / "msoffice365_handoff.md").write_text(
                "## Current State — R1 · 2026-12-06 10:00 · antigravity\nGoal: Docs\nNext step: T1\n",
                encoding="utf-8",
            )
            (docs / "msoffice365_tasks.md").write_text(
                "---\nproject: msoffice365\ntype: tasks\n---\n\n# Board\n- [ ] **T1** — Draft\n",
                encoding="utf-8",
            )
            (repo / "backlog.md").write_text("# Legacy Backlog\n", encoding="utf-8")

            t0 = time.perf_counter()
            issues = session_start.check_continuity_fast(repo, "MS Office 365")
            elapsed = time.perf_counter() - t0
            self.assertLess(elapsed, 0.050, f"check_continuity_fast took {elapsed*1000:.1f} ms")
            self.assertTrue(any("docs/msoffice365_spec.md" in i for i in issues), issues)
            self.assertTrue(any("backlog.md" in i for i in issues), issues)

            msg = session_start.build_message({"workspacePaths": [str(repo)]})
            self.assertIn("From `msoffice365_handoff.md`:", msg)
            self.assertIn("Active Ticket Board (`msoffice365_tasks.md`):", msg)
            self.assertIn("[Continuity Check]", msg)
            self.assertIn("docs/msoffice365_spec.md", msg)
            self.assertIn("run `/upgrade_project`", msg)

    def test_session_start_honors_validate_pass_json_prefix_and_case_sensitivity(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = pathlib.Path(tmp) / "Custom App"
            (repo / ".git").mkdir(parents=True)
            (repo / "validate_pass.json").write_text('{"project_prefix": "myapp"}\n', encoding="utf-8")
            docs = repo / "docs"
            docs.mkdir()
            (docs / "MYAPP_handoff.md").write_text(
                "## Current State — R1 · 2026-12-06 10:00 · antigravity\nGoal: Test\nNext step: T1\n",
                encoding="utf-8",
            )
            self.assertEqual(session_start.normalize_prefix("Custom App", root=repo), "myapp")
            issues = session_start.check_continuity_fast(repo, "Custom App")
            self.assertTrue(any("docs/myapp_handoff.md" in i for i in issues), issues)
            self.assertTrue(any("/upgrade_project" in i for i in issues), issues)

    def test_session_start_warns_on_multiple_tasks_boards_instead_of_returning_none(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = pathlib.Path(tmp) / "NVX"
            (repo / ".git").mkdir(parents=True)
            docs = repo / "docs"
            docs.mkdir()
            (docs / "nvx_phase1_tasks.md").write_text("# Phase 1\n- [ ] T1\n", encoding="utf-8")
            (docs / "nvx_phase2_tasks.md").write_text("# Phase 2\n- [ ] T2\n", encoding="utf-8")

            msg = session_start.build_message({"workspacePaths": [str(repo)]})
            self.assertIn("Multiple `*_tasks.md` boards detected", msg)
            self.assertIn("nvx_phase1_tasks.md", msg)
            self.assertIn("nvx_phase2_tasks.md", msg)
            self.assertIn("Active Ticket Board (`nvx_phase1_tasks.md`):", msg)


if __name__ == "__main__":
    unittest.main()
