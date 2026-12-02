"""The keyboard permission rule: its name, and what the RGB installer does with it."""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from case_rgb import rgb
from helpers import ROOT


class RuleNameTests(unittest.TestCase):
    def test_rule_is_read_before_systemd_grants_access(self):
        self.assertLess(rgb.ITE_RULES.name, "73-seat-late.rules")

    def test_plugin_and_installer_use_the_same_file(self):
        script = (ROOT / "loq_rgb.sh").read_text()
        self.assertIn(f"\nRULES={rgb.ITE_RULES}\n", script)


class InstallerRunTests(unittest.TestCase):
    """Runs loq_rgb.sh with the rules folder moved to a temporary one and system tools faked."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.rules, fakes, home = self.tmp / "rules.d", self.tmp / "fakes", self.tmp / "home"
        for folder in (self.rules, fakes, home / ".local/bin"):
            folder.mkdir(parents=True)
        for name, body in {"sudo": 'exec "$@"', "id": "echo 1000", "python3": "exit 0",
                           "pgrep": "exit 1",
                           "udevadm": f'echo "$@" >> "{self.tmp}/udevadm.log"'}.items():
            (fakes / name).write_text(f"#!/bin/sh\n{body}\n")
            (fakes / name).chmod(0o755)
        app = home / ".local/bin/loq-center"
        app.write_text("#!/bin/sh\n")
        app.chmod(0o755)
        script = (ROOT / "loq_rgb.sh").read_text().replace("/etc/udev/rules.d", str(self.rules))
        self.assertNotIn("/etc/udev", script)  # never touch the real system
        self.script = self.tmp / "loq_rgb.sh"
        self.script.write_text(script)
        self.env = {"HOME": str(home), "PATH": f"{fakes}{os.pathsep}{os.environ['PATH']}"}
        self.old = self.rules / "99-ite-kbd.rules"
        self.new = self.rules / rgb.ITE_RULES.name

    def run_script(self, *args):
        done = subprocess.run(["bash", str(self.script), *args], env=self.env,
                              capture_output=True, text=True, timeout=30)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_install_replaces_the_old_rule_and_reloads(self):
        self.old.write_text("old\n")
        self.run_script()
        self.assertFalse(self.old.exists())
        self.assertIn('ATTRS{idProduct}=="c993", TAG+="uaccess"', self.new.read_text())
        log = (self.tmp / "udevadm.log").read_text()
        self.assertIn("control --reload-rules", log)
        self.assertIn("--subsystem-match=hidraw", log)

    def test_uninstall_removes_both_names(self):
        self.old.write_text("old\n")
        self.new.write_text("new\n")
        self.run_script("--uninstall")
        self.assertEqual(list(self.rules.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
