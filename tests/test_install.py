import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Install(unittest.TestCase):
    def test_fresh_home(self):
        self.assertTrue((ROOT / "install.py").exists(), "No local installer")
        with tempfile.TemporaryDirectory() as h:
            for host, sub in [
                ("hermes", ".hermes/skills"),
                ("claude", ".claude/skills"),
                ("codex", ".agents/skills"),
            ]:
                env = {
                    "HOME": h,
                    "PATH": os.defpath,
                    "HERMES_HOME": str(Path(h) / ".hermes"),
                    "PYTHONNOUSERSITE": "1",
                }

                def run(*cmd):
                    return subprocess.run(
                        [sys.executable, "-I", "-B", *map(str, cmd)],
                        env=env,
                        cwd=h,
                        capture_output=True,
                        text=True,
                    )

                target = Path(h) / sub / "morning-read"
                self.assertFalse(target.exists())
                plan = run(ROOT / "install.py", host)
                self.assertEqual(plan.returncode, 0, plan.stderr)
                self.assertFalse(target.exists())
                installed = run(ROOT / "install.py", host, "--confirm")
                self.assertEqual(installed.returncode, 0, installed.stderr)
                self.assertTrue((target / "SKILL.md").is_file())
                self.assertNotEqual(
                    run(ROOT / "install.py", host, "--confirm").returncode, 0
                )
                demo = run(target / "scripts/morning.py", "demo")
                self.assertEqual(demo.returncode, 0, demo.stderr)
                self.assertTrue(Path(demo.stdout.strip()).is_file())
                self.assertNotIn(str(ROOT), Path(demo.stdout.strip()).read_text())
