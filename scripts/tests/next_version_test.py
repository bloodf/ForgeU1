#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later

"""Check preview and release names without tagging the source checkout."""

from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


class NextVersionTest(unittest.TestCase):
    def test_planned_minor_then_patch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "scripts").mkdir()
            script = root / "scripts/next_version.sh"
            shutil.copy(Path(__file__).parents[1] / script.name, script)
            (root / "vars.mk").write_text("FORGEU1_VERSION=1.1.0\n")

            def run(*args):
                return subprocess.check_output(args, cwd=root, text=True).strip()

            run("git", "init", "-q")
            run("git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                "commit", "-q", "--allow-empty", "-m", "Version fixture")
            self.assertEqual(run(script), "v1.1.0")
            run("git", "tag", "v1.0.5")
            run("git", "tag", "v2.2.0-paxx12-25")
            self.assertEqual(run(script, "dev", "abc"), "v1.1.0-develop-abc")
            self.assertEqual(run(script, "pr", "42"), "v1.1.0-pr42")
            self.assertEqual(run(script, "major"), "v2.0.0")
            self.assertEqual(run(script, "1.0.6"), "v1.0.6")
            run("git", "tag", "v1.1.0")
            self.assertEqual(run(script), "v1.1.1")
            self.assertEqual(run(script, "minor"), "v1.2.0")


if __name__ == "__main__":
    unittest.main()
