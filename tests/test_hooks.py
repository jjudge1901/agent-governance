import json
import pathlib
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "hooks"))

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

    def test_hooks_json_is_valid(self):
        data = json.loads((ROOT / "hooks" / "hooks.json").read_text(encoding="utf-8"))
        self.assertIn("agent-governance-session-start", data)
        self.assertNotIn("agent-governance-compaction-guard", data)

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
            (docs / "MYAPP_tasks.md").write_text(
                "## Status\n- **Now:** Test\n",
                encoding="utf-8",
            )
            self.assertEqual(session_start.normalize_prefix("Custom App", root=repo), "myapp")
            issues = session_start.check_continuity_fast(repo, "Custom App")
            self.assertTrue(any("docs/myapp_tasks.md" in i for i in issues), issues)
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

    def test_session_start_unified_board_injects_all_decisions_and_milestone_alert(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = pathlib.Path(tmp) / "switchboard"
            (repo / ".git").mkdir(parents=True)
            docs = repo / "docs"
            docs.mkdir()
            (docs / "switchboard_spec.md").write_text("# Spec\n", encoding="utf-8")
            decisions = "\n".join(f"- [2026-12-01] Rule {i}: keep invariant {i}." for i in range(1, 13))
            board = (
                "---\nproject: switchboard\ntype: tasks\nstatus: active\nspec: docs/switchboard_spec.md\n---\n\n"
                "# switchboard — Project Board\n\n"
                "## Status\n"
                "- **Now:** Finishing M1\n"
                "- **Next:** Review spec\n"
                "- **Blocked:** none\n"
                "- **Do not:** touch prod\n\n"
                "## Standing Decisions\n"
                f"{decisions}\n\n"
                "## Don't Repeat\n"
                "- [2026-12-28] Always run unit tests before claiming fixed [GLOBAL?]\n\n"
                "## Milestones\n\n"
                "### M1 · Core API\n"
                "- [x] (`abc1234`) **T1** — Built endpoint.\n\n"
                "### M2 · Dashboard\n"
                "- [ ] **T2** — Build dashboard view.\n\n"
                "## Parked Ideas\n"
                "- [2026-12-01] Secret parked idea should not load on Turn 1\n\n"
                "## Completed\n"
                "- [x] Old completed milestone should not load on Turn 1\n"
            )
            (docs / "switchboard_tasks.md").write_text(board, encoding="utf-8")

            msg = session_start.build_message({"workspacePaths": [str(repo)]})
            self.assertIn("Status (`switchboard_tasks.md`):", msg)
            self.assertIn("Standing Decisions (12, all active):", msg)
            self.assertIn("Rule 1: keep invariant 1.", msg)
            self.assertIn("Rule 12: keep invariant 12.", msg)
            self.assertIn("Don't Repeat (1, all active):", msg)
            self.assertIn("Always run unit tests", msg)
            self.assertIn("### M2 · Dashboard", msg)
            self.assertIn("[Milestone Complete — Full Spec Review]", msg)
            self.assertIn("`M1 · Core API`", msg)
            self.assertNotIn("Secret parked idea", msg)
            self.assertNotIn("Old completed milestone", msg)
            self.assertNotIn("[Continuity Check]", msg)

    def test_session_start_detects_spec_drift_after_5_commits(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = pathlib.Path(tmp) / "driftapp"
            repo.mkdir()
            subprocess.run(["git", "-C", str(repo), "init", "-b", "main"], check=True, capture_output=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.email", "t@example.com"], check=True, capture_output=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.name", "Test"], check=True, capture_output=True)
            docs = repo / "docs"
            docs.mkdir()
            (docs / "driftapp_tasks.md").write_text(
                "## Status\n- **Now:** Build\n## Standing Decisions\n- [2026-12-28] Stdlib only\n"
                "## Don't Repeat\n- *(None)*\n## Milestones\n### M1 · Build\n- [ ] T1\n## Parked Ideas\n- *(None)*\n",
                encoding="utf-8",
            )
            (docs / "driftapp_spec.md").write_text("# Spec\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True, capture_output=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-m", "init"], check=True, capture_output=True)
            base_sha = subprocess.run(
                ["git", "-C", str(repo), "rev-parse", "--short", "HEAD"], check=True, capture_output=True, text=True
            ).stdout.strip()
            (docs / "driftapp_spec.md").write_text(
                f"---\nproject: driftapp\ntype: spec\nstatus: active\nsynced_sha: {base_sha}\n---\n# Spec\n",
                encoding="utf-8",
            )
            for i in range(1, 6):
                (repo / f"f{i}.txt").write_text(f"step {i}\n", encoding="utf-8")
                subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True, capture_output=True)
                subprocess.run(["git", "-C", str(repo), "commit", "-m", f"feat {i}"], check=True, capture_output=True)

            msg = session_start.build_message({"workspacePaths": [str(repo)]})
            self.assertIn("[Spec Review — Drift Check]", msg)
            self.assertIn(f"synced_sha: {base_sha}", msg)


if __name__ == "__main__":
    unittest.main()
