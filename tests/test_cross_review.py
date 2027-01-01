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


class TestAuditFixesF1ToF10(unittest.TestCase):
    def _init_repo(self, repo: Path) -> None:
        repo.mkdir(parents=True, exist_ok=True)
        (repo / ".gitignore").write_text("scratch/\n", encoding="utf-8")
        for cmd in (
            ["git", "init"],
            ["git", "config", "user.name", "Test"],
            ["git", "config", "user.email", "test@example.com"],
            ["git", "add", ".gitignore"],
            ["git", "commit", "-m", "init"],
        ):
            subprocess.run(cmd, cwd=repo, check=True, capture_output=True)

    def test_f1_nul_separated_non_ascii_renamed_and_empty_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            self._init_repo(repo)
            (repo / "old name.txt").write_text("hello\n", encoding="utf-8")
            subprocess.run(["git", "add", "old name.txt"], cwd=repo, check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "base"], cwd=repo, check=True, capture_output=True)
            base = subprocess.run(
                ["git", "rev-parse", "HEAD"], cwd=repo, check=True, capture_output=True, text=True
            ).stdout.strip()

            # Rename + non-ASCII file + true empty file
            (repo / "old name.txt").unlink()
            (repo / "café file.txt").write_text("hello\n", encoding="utf-8")
            (repo / "empty.txt").write_text("", encoding="utf-8")
            subprocess.run(["git", "add", "-A"], cwd=repo, check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "rename and empty"], cwd=repo, check=True, capture_output=True)

            diffs, omissions = cr.collect_diff_files(repo, base, "HEAD")
            paths = [p for p, _ in diffs]
            self.assertIn("old name.txt", paths)
            self.assertIn("café file.txt", paths)
            self.assertIn("empty.txt", paths)
            self.assertEqual(omissions, [])
            for p, d in diffs:
                self.assertTrue(d.strip(), f"Diff text for {p} must not be empty")

    def test_f2_empty_diff_and_missing_non_diff_files_stop(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            self._init_repo(repo)
            base = subprocess.run(
                ["git", "rev-parse", "HEAD"], cwd=repo, check=True, capture_output=True, text=True
            ).stdout.strip()
            spec_path = Path(tmp) / "spec.json"
            spec_path.write_text(
                json.dumps({"goal": "G", "user": "U", "requirements": "R", "rules": "P"}),
                encoding="utf-8",
            )
            orig_find = cr.find_claude_binary
            cr.find_claude_binary = lambda: "/fake/claude"
            try:
                # Diff with no changes must stop non-zero
                rc_diff = cr.main(["--project", str(repo), "--gate", "diff", "--spec", str(spec_path), "--base", base])
                self.assertNotEqual(rc_diff, 0)
                # Plan gate with no material and no files must stop non-zero
                rc_plan = cr.main(["--project", str(repo), "--gate", "plan", "--spec", str(spec_path)])
                self.assertNotEqual(rc_plan, 0)
                # Plan gate with nonexistent file must stop non-zero
                spec_path.write_text(
                    json.dumps(
                        {"goal": "G", "user": "U", "requirements": "R", "rules": "P", "files": ["does_not_exist.md"]}
                    ),
                    encoding="utf-8",
                )
                rc_missing = cr.main(["--project", str(repo), "--gate", "plan", "--spec", str(spec_path)])
                self.assertNotEqual(rc_missing, 0)
            finally:
                cr.find_claude_binary = orig_find

    def test_f3_scans_removed_context_prefixed_unquoted_and_blocks_cred_diffs(self) -> None:
        # Prefixed unquoted secret on removed/context line must be caught
        prompt_text = " context line\n-DB_PASSWORD=SuperSecretPass99\n+x = 1\n"
        hits = cr.scan_text_for_credentials(prompt_text)
        self.assertTrue(any(h.line_number == 2 for h in hits), f"Expected hit on line 2, got {hits}")
        self.assertNotIn("SuperSecretPass99", repr(hits))

        # Diff touching .env.production must stop before sending
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            self._init_repo(repo)
            base = subprocess.run(
                ["git", "rev-parse", "HEAD"], cwd=repo, check=True, capture_output=True, text=True
            ).stdout.strip()
            (repo / ".env.production").write_text("KEY=val\n", encoding="utf-8")
            subprocess.run(["git", "add", ".env.production"], cwd=repo, check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "add env prod"], cwd=repo, check=True, capture_output=True)
            with self.assertRaises(ValueError) as cm:
                cr.collect_diff_files(repo, base, "HEAD")
            self.assertIn(".env.production", str(cm.exception))

    def test_f4_rejects_base_not_ancestor_of_head(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            self._init_repo(repo)
            # Create side branch commit, then go back to initial branch with different commit
            subprocess.run(["git", "checkout", "-b", "side"], cwd=repo, check=True, capture_output=True)
            (repo / "side.txt").write_text("s\n", encoding="utf-8")
            subprocess.run(["git", "add", "side.txt"], cwd=repo, check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "side"], cwd=repo, check=True, capture_output=True)
            side_sha = subprocess.run(
                ["git", "rev-parse", "HEAD"], cwd=repo, check=True, capture_output=True, text=True
            ).stdout.strip()
            subprocess.run(["git", "checkout", "-"], cwd=repo, check=True, capture_output=True)
            (repo / "main.txt").write_text("m\n", encoding="utf-8")
            subprocess.run(["git", "add", "main.txt"], cwd=repo, check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "main"], cwd=repo, check=True, capture_output=True)

            with self.assertRaises(ValueError) as cm:
                cr.validate_base_ancestor(repo, side_sha, "HEAD")
            self.assertIn("ancestor", str(cm.exception).lower())

    def test_f5_splits_oversized_single_file_by_hunk_and_line_within_limit(self) -> None:
        big_hunk = (
            "diff --git a/big.py b/big.py\n"
            "--- a/big.py\n"
            "+++ b/big.py\n"
            "@@ -1,2 +1,20 @@\n"
            + "".join(f"+line_{i} = 'value_{i}'\n" for i in range(1, 21))
        )
        limit = 180
        parts = cr.split_diff_parts([("big.py", big_hunk)], max_diff_chars=limit)
        self.assertGreater(len(parts), 1)
        for p in parts:
            self.assertLessEqual(len(p.diff_text), limit, f"Part {p.part_number} exceeded {limit}")
            self.assertIn("big.py", p.diff_text)
            self.assertEqual(p.files, ["big.py"])

    def test_f6_case_insensitive_cred_matching_and_walks_all_dirs_except_git(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".ENV.PROD").write_text("A=1\n", encoding="utf-8")
            (root / ".ENV.EXAMPLE").write_text("A=demo\n", encoding="utf-8")
            nm = root / "node_modules" / "pkg"
            nm.mkdir(parents=True)
            (nm / ".env.local").write_text("B=2\n", encoding="utf-8")
            (nm / "CERT.PEM").write_text("C=3\n", encoding="utf-8")
            (root / "Build").mkdir()
            (root / "Build" / "priv.KEY").write_text("D=4\n", encoding="utf-8")

            rules = cr.build_disallowed_tools(root)
            self.assertIn("Read(.ENV.PROD)", rules)
            self.assertIn("Grep(.ENV.PROD)", rules)
            self.assertIn("Read(node_modules/pkg/.env.local)", rules)
            self.assertIn("Read(node_modules/pkg/CERT.PEM)", rules)
            self.assertIn("Read(Build/priv.KEY)", rules)
            self.assertFalse(any(".ENV.EXAMPLE" in r for r in rules))

    def test_f7_retries_connection_refused_once_and_never_retries_stop_reason_refusal(self) -> None:
        conn_err = _make_json_stdout("ECONNREFUSED: connection refused by host", is_error=True, model="")
        responses = [(1, conn_err, "", False), (1, conn_err, "", False)]
        ev1, att1, _ = cr.execute_with_retry(
            invoker=lambda: responses.pop(0),
            expected_model="claude-opus-5-6",
            supplied_files=["a.py"],
        )
        self.assertEqual(ev1.outcome, "failed_temporary")
        self.assertEqual(att1, 2)

        refusal_payload = json.dumps(
            {
                "is_error": False,
                "stop_reason": "refusal",
                "result": "I cannot assist with this request.",
                "modelUsage": {"claude-opus-5-6": {"canonicalModel": "claude-opus-5-6"}},
                "permission_denials": [],
            }
        )
        ev2, att2, _ = cr.execute_with_retry(
            invoker=lambda: (0, refusal_payload, "", False),
            expected_model="claude-opus-5-6",
            supplied_files=["a.py"],
        )
        self.assertEqual(ev2.outcome, "failed_needs_action")
        self.assertEqual(att2, 1)

    def test_f8_non_utf8_file_stops_loudly_and_names_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            self._init_repo(repo)
            base = subprocess.run(
                ["git", "rev-parse", "HEAD"], cwd=repo, check=True, capture_output=True, text=True
            ).stdout.strip()
            # Write Latin-1 text (not valid UTF-8, not NUL-binary)
            (repo / "latin1.txt").write_bytes(b"caf\xe9 = 1\n")
            subprocess.run(["git", "add", "latin1.txt"], cwd=repo, check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "latin1"], cwd=repo, check=True, capture_output=True)
            with self.assertRaises(ValueError) as cm:
                cr.collect_diff_files(repo, base, "HEAD")
            self.assertIn("latin1.txt", str(cm.exception))

    def test_f9_accepts_exact_supplied_path_containing_dash_or_colon_spaces(self) -> None:
        tricky = "notes - draft/item - 1.txt"
        rep = _good_report([tricky])
        cov = cr.parse_and_check_coverage(rep, supplied_files=[tricky])
        self.assertTrue(cov.ok, cov.errors)

    def test_f10_accepts_only_opus_5_6_during_trial(self) -> None:
        with self.assertRaises(ValueError):
            cr.build_claude_command("/fake/claude", Path("."), model="claude-sonnet-5-5")


class TestAuditFixesF11ToF14(unittest.TestCase):
    def _init_repo(self, repo: Path) -> None:
        repo.mkdir(parents=True, exist_ok=True)
        (repo / ".gitignore").write_text("scratch/\n", encoding="utf-8")
        for cmd in (
            ["git", "init"],
            ["git", "config", "user.name", "Test"],
            ["git", "config", "user.email", "test@example.com"],
            ["git", "add", ".gitignore"],
            ["git", "commit", "-m", "init"],
        ):
            subprocess.run(cmd, cwd=repo, check=True, capture_output=True)

    def test_f11_detects_quoted_json_secret_keys(self) -> None:
        json_text = '{\n  "password": "myRealSecret99",\n  "db_password": "anotherRealSecret88"\n}\n'
        hits = cr.scan_text_for_credentials(json_text)
        hit_lines = [h.line_number for h in hits]
        self.assertIn(2, hit_lines, f"Expected hit on line 2, got {hits}")
        self.assertIn(3, hit_lines, f"Expected hit on line 3, got {hits}")
        self.assertNotIn("myRealSecret99", repr(hits))
        self.assertNotIn("anotherRealSecret88", repr(hits))

    def test_f12_code_expressions_pass_while_literals_and_config_values_flag(self) -> None:
        safe_code_diff = (
            "diff --git a/auth.py b/auth.py\n"
            "+++ b/auth.py\n"
            "@@ -1,1 +1,6 @@\n"
            "+token = get_token(request)\n"
            "+password = form.password.data\n"
            "+this.token = generateToken();\n"
            "+password: SecretStr\n"
            "+token: Optional[str] = None\n"
        )
        self.assertEqual(cr.scan_diff_for_credentials(safe_code_diff), [])
        self.assertEqual(cr.scan_text_for_credentials(safe_code_diff), [])

        # Quoted literal in code MUST still flag
        bad_code_diff = (
            "diff --git a/auth.py b/auth.py\n"
            "+++ b/auth.py\n"
            "@@ -1,1 +1,2 @@\n"
            '+password = "RealPass9988"\n'
        )
        self.assertEqual(len(cr.scan_diff_for_credentials(bad_code_diff)), 1)
        self.assertEqual(len(cr.scan_text_for_credentials(bad_code_diff)), 1)

        # Pure config line NAME=value MUST still flag
        cfg_text = "DB_PASSWORD=RealConfigPass99\n"
        self.assertEqual(len(cr.scan_text_for_credentials(cfg_text)), 1)

    def test_f13_omissions_only_diff_returns_incomplete_without_calling_claude_and_mixed_names_lockfiles(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            self._init_repo(repo)
            base = subprocess.run(
                ["git", "rev-parse", "HEAD"], cwd=repo, check=True, capture_output=True, text=True
            ).stdout.strip()
            (repo / "package-lock.json").write_text('{"lockfileVersion": 3}\n', encoding="utf-8")
            subprocess.run(["git", "add", "package-lock.json"], cwd=repo, check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "lockfile only"], cwd=repo, check=True, capture_output=True)

            spec_path = Path(tmp) / "spec.json"
            spec_path.write_text(
                json.dumps({"goal": "G", "user": "U", "requirements": "R", "rules": "P"}),
                encoding="utf-8",
            )

            claude_called = []
            orig_run = cr._run_cmd
            orig_find = cr.find_claude_binary

            def guard_run(cmd, cwd, stdin_text=None, timeout=cr.DEFAULT_TIMEOUT_SECONDS):
                if cmd and cmd[0] == "/fake/claude":
                    claude_called.append(cmd)
                return orig_run(cmd, cwd, stdin_text=stdin_text, timeout=timeout)

            cr.find_claude_binary = lambda: "/fake/claude"
            cr._run_cmd = guard_run
            try:
                import io
                from contextlib import redirect_stdout

                buf = io.StringIO()
                with redirect_stdout(buf):
                    rc = cr.main(
                        ["--project", str(repo), "--gate", "diff", "--spec", str(spec_path), "--base", base]
                    )
            finally:
                cr.find_claude_binary = orig_find
                cr._run_cmd = orig_run

            self.assertNotEqual(rc, 0)
            self.assertEqual(claude_called, [], "Claude must not be called for omissions-only diffs")
            out = json.loads(buf.getvalue())
            self.assertEqual(out["overall"], "incomplete: no reviewable content")
            self.assertIn("package-lock.json", out["standard_omissions"])

        # Mixed diff prompt must explicitly name changed lock files
        prompt = cr.render_prompt(
            gate="diff",
            spec={"goal": "G", "user": "U", "requirements": "R", "rules": "P"},
            material="diff --git a/app.js b/app.js\n+const x = 1;\n",
            part_number=1,
            total_parts=1,
            all_changed_files=["app.js", "package-lock.json"],
            standard_omissions=["package-lock.json"],
            base_ref="aaa1111",
            head_ref="bbb2222",
        )
        self.assertIn("Changed lock files:", prompt)
        self.assertIn("package-lock.json", prompt)

    def test_f14_needs_action_beats_temporary_whole_codes_and_strict_placeholders(self) -> None:
        # Usage limit message that also mentions "timeout" or "1503" must NOT retry
        err_out = _make_json_stdout(
            "You hit your usage limit after 1503ms timeout.", is_error=True, model=""
        )
        ev, attempts, _ = cr.execute_with_retry(
            invoker=lambda: (1, err_out, "", False),
            expected_model="claude-opus-5-6",
            supplied_files=["a.py"],
        )
        self.assertEqual(ev.outcome, "failed_needs_action")
        self.assertEqual(attempts, 1)

        # Error with "1503" (not whole HTTP code 503) must NOT be treated as temporary 503
        err_1503 = _make_json_stdout("Fatal error code 1503 occurred.", is_error=True, model="")
        ev2, att2, _ = cr.execute_with_retry(
            invoker=lambda: (1, err_1503, "", False),
            expected_model="claude-opus-5-6",
            supplied_files=["a.py"],
        )
        self.assertEqual(ev2.outcome, "failed_needs_action")
        self.assertEqual(att2, 1)

        # Real secret containing substring "test" inside a longer value must STILL be flagged
        real_with_test = 'DB_PASSWORD="prod_test_98a7f6c5e4d3"\n'
        self.assertEqual(len(cr.scan_text_for_credentials(real_with_test)), 1)
        # Clear placeholder must still be ignored
        clear_placeholder = 'DB_PASSWORD="your_password_here"\n'
        self.assertEqual(len(cr.scan_text_for_credentials(clear_placeholder)), 0)


class TestAuditFixesF15ToF17(unittest.TestCase):
    def test_f15_config_capital_dots_symbols_yaml_lists_and_js_backticks(self) -> None:
        cfg_diff = (
            "diff --git a/config.yml b/config.yml\n"
            "+++ b/config.yml\n"
            "@@ -1,1 +1,5 @@\n"
            "+password: CapitalPass123\n"
            "+db_password: pass.word.99\n"
            "+api_key: sym!pass#99(x)\n"
            "+  - password: YamlListPass99\n"
        )
        hits = cr.scan_diff_for_credentials(cfg_diff)
        self.assertEqual(len(hits), 4, f"Expected 4 config hits, got {hits}")
        prompt_hits = cr.scan_text_for_credentials(cfg_diff)
        self.assertEqual(len(prompt_hits), 4, f"Expected 4 prompt hits, got {prompt_hits}")

        # JS backtick literal MUST flag; backtick with ${ interpolation MUST pass
        js_diff = (
            "diff --git a/app.js b/app.js\n"
            "+++ b/app.js\n"
            "@@ -1,1 +1,3 @@\n"
            "+const password = `BacktickSecret99`;\n"
            "+const token = `Bearer ${userToken}`;\n"
        )
        js_hits = cr.scan_diff_for_credentials(js_diff)
        self.assertEqual(len(js_hits), 1, f"Expected 1 JS backtick hit, got {js_hits}")
        self.assertEqual(js_hits[0].line_number, 1)

        # All 5 existing must-pass code examples must still pass
        safe_code_diff = (
            "diff --git a/auth.py b/auth.py\n"
            "+++ b/auth.py\n"
            "@@ -1,1 +1,6 @@\n"
            "+token = get_token(request)\n"
            "+password = form.password.data\n"
            "+this.token = generateToken();\n"
            "+password: SecretStr\n"
            "+token: Optional[str] = None\n"
        )
        self.assertEqual(cr.scan_diff_for_credentials(safe_code_diff), [])
        self.assertEqual(cr.scan_text_for_credentials(safe_code_diff), [])

    def test_f16_split_js_file_preserves_file_type_in_every_part(self) -> None:
        big_js = (
            "diff --git a/auth.js b/auth.js\n"
            "--- a/auth.js\n"
            "+++ b/auth.js\n"
            "@@ -1,1 +1,20 @@\n"
            + "".join(f"+function f{i}() {{ token = previousToken; return {i}; }}\n" for i in range(1, 21))
        )
        # Put pure 'token = previousToken' lines so non-code scanner would false-flag if file type is lost
        big_js_pure = (
            "diff --git a/auth.js b/auth.js\n"
            "--- a/auth.js\n"
            "+++ b/auth.js\n"
            "@@ -1,1 +1,20 @@\n"
            + "".join(f"+token = previousToken\n+const step{i} = {i};\n" for i in range(1, 21))
        )
        parts = cr.split_diff_parts([("auth.js", big_js_pure)], max_diff_chars=220)
        self.assertGreater(len(parts), 1)
        for p in parts:
            self.assertLessEqual(len(p.diff_text), 220)
            prompt = cr.render_prompt(
                gate="diff",
                spec={"goal": "G", "user": "U", "requirements": "R", "rules": "P"},
                material=p.diff_text,
                part_number=p.part_number,
                total_parts=p.total_parts,
                all_changed_files=["auth.js"],
                standard_omissions=[],
                base_ref="aaa1111",
                head_ref="bbb2222",
            )
            hits = cr.scan_text_for_credentials(prompt)
            self.assertEqual(hits, [], f"Part {p.part_number} lost .js file type and false-flagged: {hits}")

    def test_f17_blocks_scratch_reviews_in_project_and_main_checkout(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            main_root = Path(tmp) / "main_repo"
            wt_root = Path(tmp) / "wt_repo"
            main_root.mkdir()
            wt_root.mkdir()
            rules = cr.build_disallowed_tools(wt_root, main_checkout=main_root)
            self.assertIn("Read(scratch/reviews/**)", rules)
            self.assertIn("Grep(scratch/reviews/**)", rules)
            main_reviews = (main_root / "scratch" / "reviews").resolve().as_posix()
            self.assertTrue(
                any(main_reviews in r and r.startswith("Read(") for r in rules),
                f"Expected main_checkout Read block in {rules}",
            )
            self.assertTrue(
                any(main_reviews in r and r.startswith("Grep(") for r in rules),
                f"Expected main_checkout Grep block in {rules}",
            )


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
