import json
from pathlib import Path
import subprocess
import sqlite3
import sys
import tempfile
import unittest
from proofguard.core import (
    GuardError, initialize, snapshot, run_check, gate, add_note, context, read_config, connect
)


class ProofGuardTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        initialize(self.root)
        self.configure([sys.executable, "-c", "print('ok')"])
        self.file = self.root / "example.txt"
        self.file.write_text("first")

    def configure(self, argv, required=None, other=None):
        checks = {"tests": {"argv": argv, "timeout_seconds": 10}}
        if other:
            checks.update(other)
        (self.root / "proofguard.json").write_text(json.dumps({
            "version": 1, "required": required or ["tests"], "checks": checks
        }))

    def test_missing_evidence(self):
        self.assertEqual(gate(self.root)["status"], "BLOCKED")
        self.assertEqual(gate(self.root)["checks"][0]["status"], "MISSING")

    def test_passing_check_verifies(self):
        self.assertEqual(run_check(self.root, "tests")["status"], "PASS")
        self.assertEqual(gate(self.root)["status"], "VERIFIED")

    def test_edit_invalidates_pass(self):
        run_check(self.root, "tests")
        self.file.write_text("second")
        self.assertEqual(gate(self.root)["checks"][0]["status"], "STALE")

    def test_untracked_file_invalidates_pass(self):
        run_check(self.root, "tests")
        (self.root / "new.py").write_text("print(1)")
        self.assertEqual(gate(self.root)["status"], "BLOCKED")

    def test_deleted_tracked_file_invalidates_pass(self):
        subprocess.run(["git", "-C", str(self.root), "add", "example.txt"], check=True)
        run_check(self.root, "tests")
        self.file.unlink()
        self.assertEqual(gate(self.root)["status"], "BLOCKED")

    def test_config_change_invalidates(self):
        run_check(self.root, "tests")
        self.configure([sys.executable, "-c", "print('changed')"])
        self.assertEqual(gate(self.root)["status"], "BLOCKED")

    def test_failed_check_blocks(self):
        self.configure([sys.executable, "-c", "raise SystemExit(7)"])
        result = run_check(self.root, "tests")
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["exit_code"], 7)
        self.assertEqual(gate(self.root)["checks"][0]["status"], "FAIL")

    def test_repeat_failure_blocked(self):
        self.configure([sys.executable, "-c", "raise SystemExit(7)"])
        run_check(self.root, "tests")
        self.assertEqual(run_check(self.root, "tests")["status"], "BLOCKED_REPEAT")
        self.assertEqual(run_check(self.root, "tests", retry=True)["status"], "FAIL")

    def test_changed_input_allows_retry(self):
        self.configure([sys.executable, "-c", "raise SystemExit(2)"])
        run_check(self.root, "tests")
        self.file.write_text("changed")
        self.assertEqual(run_check(self.root, "tests")["status"], "FAIL")

    def test_mutation_during_check_is_stale(self):
        self.configure([sys.executable, "-c", "from pathlib import Path; Path('example.txt').write_text('mutated')"])
        self.assertEqual(run_check(self.root, "tests")["status"], "STALE")
        self.assertEqual(gate(self.root)["status"], "BLOCKED")

    def test_multiple_required_checks(self):
        self.configure([sys.executable, "-c", "pass"], ["tests", "lint"], {
            "lint": {"argv": [sys.executable, "-c", "pass"]}
        })
        run_check(self.root, "tests")
        self.assertEqual(gate(self.root)["status"], "BLOCKED")
        run_check(self.root, "lint")
        self.assertEqual(gate(self.root)["status"], "VERIFIED")

    def test_unknown_check(self):
        with self.assertRaises(GuardError):
            run_check(self.root, "typo")

    def test_invalid_config(self):
        (self.root / "proofguard.json").write_text('{"version":1,"checks":{}}')
        with self.assertRaises(GuardError):
            read_config(self.root)

    def test_invalid_shell_string(self):
        self.configure("echo test")
        with self.assertRaises(GuardError):
            read_config(self.root)

    def test_notes_do_not_invalidate_snapshot(self):
        run_check(self.root, "tests")
        add_note(self.root, "decision", "Use local state")
        self.assertEqual(gate(self.root)["status"], "VERIFIED")
        self.assertEqual(context(self.root)["notes"][0]["body"], "Use local state")

    def test_context_respects_bound(self):
        for i in range(10):
            add_note(self.root, "constraint", str(i) + "x" * 150)
        data = context(self.root, 300)
        self.assertLessEqual(data["notes_chars"], 300)
        self.assertTrue(data["notes"])

    def test_context_rejects_bad_kind(self):
        with self.assertRaises(GuardError):
            add_note(self.root, "command", "anything")

    def test_noncanonical_root_resolves_before_containment_check(self):
        alternate = self.root / ".." / self.root.name
        self.assertEqual(snapshot(alternate), snapshot(self.root))

    def test_ignore_untracked_gitignored(self):
        (self.root / ".gitignore").write_text("ignored.txt\n")
        before = snapshot(self.root)
        (self.root / "ignored.txt").write_text("ignored")
        self.assertEqual(snapshot(self.root), before)

    def test_init_refuses_overwrite(self):
        with self.assertRaises(GuardError):
            initialize(self.root)

    def test_no_raw_output_persisted(self):
        self.configure([sys.executable, "-c", "print('SENSITIVE_SAMPLE_9X')"])
        result = run_check(self.root, "tests")
        self.assertEqual(len(result["output_sha256"]), 64)
        db = (self.root / ".proofguard" / "evidence.sqlite3").read_bytes()
        self.assertNotIn(b"SENSITIVE_SAMPLE_9X", db)

    def test_connection_closed_after_use(self):
        with connect(self.root) as db:
            db.execute("SELECT 1")
        with self.assertRaises(sqlite3.ProgrammingError):
            db.execute("SELECT 1")

    def test_bad_executable_fails_closed(self):
        self.configure(["proofguard-nonexistent-executable-zxc23"])
        self.assertEqual(run_check(self.root, "tests")["status"], "FAIL")

    def test_cli_exit_codes(self):
        cmd = [sys.executable, "-m", "proofguard", "--root", str(self.root), "gate"]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(json.loads(proc.stdout)["status"], "BLOCKED")


if __name__ == "__main__":
    unittest.main()
