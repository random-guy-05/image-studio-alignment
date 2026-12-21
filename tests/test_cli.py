"""Exercise the workspace and command dispatch without a graphical session."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CLI = Path(__file__).resolve().parents[1] / "src" / "image_studio.py"


class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.cli = self.root / CLI.name
        self.cli.write_bytes(CLI.read_bytes())
        self.assertEqual(self.call("init").returncode, 0)
        self.image = self.root / "screenshots/dots.png"

    def call(self, *args):
        return subprocess.run([sys.executable, self.cli, *args], cwd=self.root,
                              capture_output=True, text=True, stdin=subprocess.DEVNULL)

    def test_clean_preserves_input(self):
        self.image.write_bytes(b"sample")
        report = self.root / "targets.json"
        report.touch()
        self.assertEqual(self.call("clean").returncode, 0)
        self.assertEqual(self.image.read_bytes(), b"sample")
        self.assertFalse(report.exists())

    def test_verify_and_status_forward_exit_code(self):
        self.assertIn("No screenshots", self.call("verify").stderr)
        self.image.touch()
        (self.root / "verify_alignment.py").write_text("raise SystemExit(7)")
        for command in ["verify", "status"]:
            self.assertEqual(self.call(command).returncode, 7)

    def test_complete_uses_explicit_tolerance(self):
        self.image.touch()
        (self.root / "complete_alignment.py").write_text("import sys; print(sys.argv[1:])")
        self.assertIn("2.5", self.call("complete", "--tolerance", "2.5").stdout)
        for invalid in ["nan", "inf", "-1"]:
            self.assertEqual(self.call("complete", "--tolerance", invalid).returncode, 2)

    def test_workflow_uses_one_tolerance_before_any_mouse_movement(self):
        self.image.touch()
        for name in ("grid_detect", "prepare_targets", "align", "complete_alignment"):
            (self.root / (name + ".py")).write_text(
                f"import sys; print('{name}', *sys.argv[1:])"
            )
        def workflow(response):
            return subprocess.run(
                [sys.executable, self.cli, "run"], cwd=self.root,
                input=response, capture_output=True, text=True,
            )

        invalid = workflow("y\nnan\n")
        self.assertNotEqual(invalid.returncode, 0)
        self.assertNotIn("prepare_targets", invalid.stdout)
        valid = workflow("y\n2.5\n")
        self.assertEqual(valid.returncode, 0, valid.stderr)
        self.assertIn("align --tolerance 2.5", valid.stdout)
        self.assertIn("complete_alignment --tolerance 2.5", valid.stdout)


    @unittest.skipUnless(shutil.which("node"), "Node.js is required for the launcher")
    def test_subcommand_help_needs_no_virtualenv(self):
        (self.root / "bin").mkdir()
        (self.root / "src").mkdir()
        launcher = self.root / "bin/image-studio.js"
        shutil.copy(CLI.parents[1] / "bin/image-studio.js", launcher)
        shutil.copy(self.cli, self.root / "src")
        result = subprocess.run(["node", launcher, "run", "--help"], cwd=self.root,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("--tolerance", result.stdout)
        self.assertFalse((self.root / ".venv").exists())
