"""Unit tests for scripts/cross_review.py (v04 cross-tool review runner)."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import cross_review as cr  # noqa: E402


def _make_json_stdout(
    result: str,
    is_error: bool = False,
    subtype: str = "success",
    model: str = "claude-opus-5-6",
    denials: list | None = None,
) -> str:
    payload = {
        "is_error": is_error,
        "subtype": subtype,
        "result": result,
        "modelUsage": {
            model: {"canonicalModel": model, "inputTokens": 10, "outputTokens": 20}
        }
        if model
        else {},
        "permission_denials": denials or [],
    }
    return json.dumps(payload)


def _good_report(reviewed: list[str], not_reviewed: list[str] | None = None, status: str = "Status: complete") -> str:
    rev_lines = "\n".join(f"- {p}" for p in reviewed) if reviewed else "- none"
    not_lines = "\n".join(f"- {p}" for p in not_reviewed) if not_reviewed else "- none"
    return (
        "Approved exclusions: none.\n\n"
        "No findings.\n\n"
        f"## Reviewed\n{rev_lines}\n\n"
        f"## Not reviewed\n{not_lines}\n\n"
        "## Unknowns\n- none\n\n"
        f"{status}"
    )


class TestExactSaveAndSanitization(unittest.TestCase):
    def test_save_report_exact_preserves_lf_line_endings_and_never_overwrites(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            main_checkout = Path(tmp)
            text = "Line 1\nLine 2\n## Reviewed\n- app.py\nStatus: complete\n"
            p1 = cr.save_report_exact(
                main_checkout=main_checkout,
                branch="claude/feature/review",
                short_sha="abc1234",
                gate="diff",
                report_text=text,
                timestamp="20270101-120000",
            )
            p2 = cr.save_report_exact(
                main_checkout=main_checkout,
                branch="claude/feature/review",
                short_sha="abc1234",
                gate="diff",
                report_text=text,
                timestamp="20270101-120000",
            )
            self.assertNotEqual(p1, p2)
            self.assertIn("claude-feature-review", p1.name)
            self.assertNotIn("/", p1.name)
            raw_bytes = p1.read_bytes()
            self.assertNotIn(b"\r\n", raw_bytes)
            self.assertEqual(raw_bytes, text.encode("utf-8"))


class TestCoverageAndStatusParsing(unittest.TestCase):
    def test_valid_report_passes(self) -> None:
        rep = _good_report(["src/app.py"], ["package-lock.json"])
        cov = cr.parse_and_check_coverage(
            rep,
            supplied_files=["src/app.py"],
            standard_omissions=["package-lock.json"],
        )
        self.assertTrue(cov.ok, cov.errors)
        self.assertEqual(cov.status_line, "Status: complete")

    def test_cutoff_report_never_passes(self) -> None:
        cutoff = "Approved exclusions: none.\n\n## Reviewed\n- src/app.py\n\n## Not reviewed\n- none\n\n## Unknowns\n- no"
        cov = cr.parse_and_check_coverage(cutoff, supplied_files=["src/app.py"])
        self.assertFalse(cov.ok)
        self.assertTrue(any("valid status line" in e for e in cov.errors))

    def test_missing_file_fails_coverage(self) -> None:
        rep = _good_report(["src/a.py"])
        cov = cr.parse_and_check_coverage(rep, supplied_files=["src/a.py", "src/b.py"])
        self.assertFalse(cov.ok)
        self.assertTrue(any("src/b.py" in e for e in cov.errors))

    def test_extra_text_beside_path_is_rejected(self) -> None:
        rep = _good_report(["`src/app.py`: looks clean"])
        cov = cr.parse_and_check_coverage(rep, supplied_files=["src/app.py"])
        self.assertFalse(cov.ok)
        self.assertTrue(any("Extra formatting or text" in e for e in cov.errors))


class TestEvaluationAndRetries(unittest.TestCase):
    def test_subtype_success_with_is_error_true_is_rejected_without_retry(self) -> None:
        stdout = _make_json_stdout(
            "There's an issue with the selected model (bad-model).",
            is_error=True,
            subtype="success",
            model="",
        )
        ev, attempts, _ = cr.execute_with_retry(
            invoker=lambda: (1, stdout, "", False),
            expected_model="claude-opus-5-6",
            supplied_files=["a.py"],
        )
        self.assertEqual(ev.outcome, "failed_needs_action")
        self.assertEqual(attempts, 1)

    def test_wrong_model_rejected_without_retry(self) -> None:
        stdout = _make_json_stdout(_good_report(["a.py"]), is_error=False, model="claude-sonnet-4-5")
        ev, attempts, _ = cr.execute_with_retry(
            invoker=lambda: (0, stdout, "", False),
            expected_model="claude-opus-5-6",
            supplied_files=["a.py"],
        )
        self.assertEqual(ev.outcome, "failed_needs_action")
        self.assertEqual(attempts, 1)

    def test_timeout_retries_once_then_succeeds(self) -> None:
        good_out = _make_json_stdout(_good_report(["a.py"]))
        responses = [(-1, "", "timeout", True), (0, good_out, "", False)]
        ev, attempts, _ = cr.execute_with_retry(
            invoker=lambda: responses.pop(0),
            expected_model="claude-opus-5-6",
            supplied_files=["a.py"],
        )
        self.assertEqual(ev.outcome, "complete")
        self.assertEqual(attempts, 2)

    def test_connection_error_retries_once(self) -> None:
        err_out = _make_json_stdout("ECONNRESET network error", is_error=True, model="")
        responses = [(1, err_out, "", False), (1, err_out, "", False)]
        ev, attempts, _ = cr.execute_with_retry(
            invoker=lambda: responses.pop(0),
            expected_model="claude-opus-5-6",
            supplied_files=["a.py"],
        )
        self.assertEqual(ev.outcome, "failed_temporary")
        self.assertEqual(attempts, 2)

    def test_incomplete_report_retries_once(self) -> None:
        bad_out = _make_json_stdout("cut off mid sentence")
        good_out = _make_json_stdout(_good_report(["a.py"]))
        responses = [(0, bad_out, "", False), (0, good_out, "", False)]
        ev, attempts, _ = cr.execute_with_retry(
            invoker=lambda: responses.pop(0),
            expected_model="claude-opus-5-6",
            supplied_files=["a.py"],
        )
        self.assertEqual(ev.outcome, "complete")
        self.assertEqual(attempts, 2)

    def test_usage_limit_does_not_retry(self) -> None:
        err_out = _make_json_stdout("You have hit your usage limit.", is_error=True, model="")
        ev, attempts, _ = cr.execute_with_retry(
            invoker=lambda: (1, err_out, "", False),
            expected_model="claude-opus-5-6",
            supplied_files=["a.py"],
        )
        self.assertEqual(ev.outcome, "failed_needs_action")
        self.assertEqual(attempts, 1)


class TestEnvBlockingCredentialScanAndSplitting(unittest.TestCase):
    def test_blocks_all_env_files_except_env_example_including_subfolders(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".env").write_text("A=1\n", encoding="utf-8")
            (root / ".env.production").write_text("A=2\n", encoding="utf-8")
            (root / ".env.test").write_text("A=3\n", encoding="utf-8")
            (root / ".env.example").write_text("A=demo\n", encoding="utf-8")
            sub = root / "services" / "api"
            sub.mkdir(parents=True)
            (sub / ".env.local").write_text("A=4\n", encoding="utf-8")
            (sub / ".env.example").write_text("A=demo\n", encoding="utf-8")

            blocked = cr.find_blocked_env_files(root)
            self.assertEqual(
                blocked,
                [".env", ".env.production", ".env.test", "services/api/.env.local"],
            )
            rules = cr.build_disallowed_tools(root)
            self.assertIn("Read(.env.production)", rules)
            self.assertIn("Grep(.env.production)", rules)
            self.assertIn("Read(services/api/.env.local)", rules)
            self.assertIn("Grep(services/api/.env.local)", rules)
            self.assertFalse(any(".env.example" in r for r in rules))

    def test_credential_scanner_flags_file_and_line_without_leaking_value(self) -> None:
        secret_val = "AKIA" + "1234567890ABCDEF"
        diff = (
            "diff --git a/config.py b/config.py\n"
            "+++ b/config.py\n"
            "@@ -1,2 +1,3 @@\n"
            " x = 1\n"
            f"+AWS_KEY = '{secret_val}'\n"
        )
        hits = cr.scan_diff_for_credentials(diff)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].file_path, "config.py")
        self.assertEqual(hits[0].line_number, 2)
        self.assertNotIn(secret_val, repr(hits[0]))

    def test_split_diff_parts_keeps_all_files_and_numbers_parts(self) -> None:
        diffs = [
            ("a.py", "a" * 60),
            ("b.py", "b" * 60),
            ("c.py", "c" * 60),
        ]
        parts = cr.split_diff_parts(diffs, max_diff_chars=100)
        self.assertEqual(len(parts), 3)
        self.assertEqual([p.part_number for p in parts], [1, 2, 3])
        self.assertTrue(all(p.total_parts == 3 for p in parts))
        flattened = [f for p in parts for f in p.files]
        self.assertEqual(flattened, ["a.py", "b.py", "c.py"])


class TestDiffPromptChecksAndKnownMistakes(unittest.TestCase):
    def _base_spec(self) -> dict:
        return {
            "goal": "Add multiply helper.",
            "user": "Maintainer",
            "requirements": "Add multiply(a, b).",
            "rules": "Stdlib only.",
        }

    def test_diff_prompt_includes_all_six_checks_k1_and_project_known_mistakes(self) -> None:
        spec = self._base_spec()
        spec["project_known_mistakes"] = ["P1: Never import third-party packages."]
        prompt = cr.render_prompt(
            gate="diff",
            spec=spec,
            material="diff --git a/calc.py b/calc.py\n+def multiply(a, b): return a * b\n",
            part_number=1,
            total_parts=1,
            all_changed_files=["calc.py"],
            standard_omissions=[],
            base_ref="aaa1111",
            head_ref="bbb2222",
        )
        for check_name, check_desc in cr.CODE_REVIEW_CHECKS:
            self.assertIn(f"**{check_name}:** {check_desc}", prompt)
        self.assertIn("**K1:**", prompt)
        self.assertIn("Hardcoded specifics: a person's name, email, ID, personal file path", prompt)
        self.assertIn('if user == "Pat"', prompt)
        self.assertIn("P1: Never import third-party packages.", prompt)

    def test_diff_prompt_stops_if_shared_known_mistakes_missing(self) -> None:
        with self.assertRaises(ValueError) as cm:
            cr.render_prompt(
                gate="diff",
                spec=self._base_spec(),
                material="diff",
                part_number=1,
                total_parts=1,
                all_changed_files=["calc.py"],
                standard_omissions=[],
                base_ref="aaa1111",
                head_ref="bbb2222",
                shared_known_mistakes=(),
            )
        self.assertIn("Shared known-mistakes list is missing", str(cm.exception))

    def test_main_diff_sends_six_checks_and_k1_in_stdin_prompt_to_claude(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            repo.mkdir()
            (repo / ".gitignore").write_text("scratch/\n", encoding="utf-8")
            (repo / "calc.py").write_text("def add(a, b): return a + b\n", encoding="utf-8")
            for cmd in (
                ["git", "init"],
                ["git", "config", "user.name", "Test"],
                ["git", "config", "user.email", "test@example.com"],
                ["git", "add", ".gitignore", "calc.py"],
                ["git", "commit", "-m", "c1"],
            ):
                subprocess.run(cmd, cwd=repo, check=True, capture_output=True)
            base_sha = subprocess.run(
                ["git", "rev-parse", "HEAD"], cwd=repo, check=True, capture_output=True, text=True
            ).stdout.strip()
            (repo / "calc.py").write_text(
                "def add(a, b): return a + b\ndef mul(a, b): return a * b\n", encoding="utf-8"
            )
            subprocess.run(["git", "add", "calc.py"], cwd=repo, check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "c2"], cwd=repo, check=True, capture_output=True)

            spec_path = Path(tmp) / "spec.json"
            spec_path.write_text(json.dumps(self._base_spec()), encoding="utf-8")

            captured_prompts: list[str] = []
            orig_run_cmd = cr._run_cmd
            orig_find = cr.find_claude_binary

            def fake_run_cmd(cmd, cwd, stdin_text=None, timeout=cr.DEFAULT_TIMEOUT_SECONDS):
                if cmd and cmd[0] == "/fake/claude":
                    captured_prompts.append(stdin_text or "")
                    return subprocess.CompletedProcess(
                        cmd, 0, _make_json_stdout(_good_report(["calc.py"])), ""
                    )
                return orig_run_cmd(cmd, cwd, stdin_text=stdin_text, timeout=timeout)

            cr.find_claude_binary = lambda: "/fake/claude"
            cr._run_cmd = fake_run_cmd
            try:
                rc = cr.main(
                    [
                        "--project",
                        str(repo),
                        "--gate",
                        "diff",
                        "--spec",
                        str(spec_path),
                        "--base",
                        base_sha,
                        "--head",
                        "HEAD",
                    ]
                )
            finally:
                cr.find_claude_binary = orig_find
                cr._run_cmd = orig_run_cmd

            self.assertEqual(rc, 0)
            self.assertEqual(len(captured_prompts), 1)
            sent = captured_prompts[0]
            for check_name, check_desc in cr.CODE_REVIEW_CHECKS:
                self.assertIn(f"**{check_name}:** {check_desc}", sent)
            self.assertIn("**K1:**", sent)
            self.assertIn('if user == "Pat"', sent)


class TestGitContextHeadCheck(unittest.TestCase):
    def test_rejects_head_not_matching_checked_out_commit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / ".gitignore").write_text("scratch/\n", encoding="utf-8")
            (repo / "a.txt").write_text("one\n", encoding="utf-8")
            for cmd in (
                ["git", "init"],
                ["git", "config", "user.name", "Test"],
                ["git", "config", "user.email", "test@example.com"],
                ["git", "add", ".gitignore", "a.txt"],
                ["git", "commit", "-m", "c1"],
            ):
                subprocess.run(cmd, cwd=repo, check=True, capture_output=True)
            c1 = subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, check=True, capture_output=True, text=True).stdout.strip()
            (repo / "a.txt").write_text("two\n", encoding="utf-8")
            subprocess.run(["git", "add", "a.txt"], cwd=repo, check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "c2"], cwd=repo, check=True, capture_output=True)

            ctx = cr.resolve_git_context(repo, head_ref="HEAD")
            self.assertEqual(ctx["checkout_root"], repo.resolve())

            with self.assertRaises(ValueError) as cm:
                cr.resolve_git_context(repo, head_ref=c1)
            self.assertIn("does not match", str(cm.exception))


if __name__ == "__main__":
    unittest.main()
