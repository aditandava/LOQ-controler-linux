"""The Hyprland hooks the installer writes to userprefs.conf (HyDE without hyprland.lua)."""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from helpers import ROOT

APP_CLASS = "^(loq-center|dev[.]loqcenter[.]App)$"


class UserprefsHookTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.conf = self.tmp / "config/hypr/userprefs.conf"
        self.conf.parent.mkdir(parents=True)
        self.conf.write_text("# my own settings\nexec-once = waybar\n")
        (self.tmp / "data").mkdir()
        (self.tmp / "fakes").mkdir()

    def fake_hyprland(self, version):
        """A hyprctl that reports `version` (None: no Hyprland installed)."""
        if version is None:
            return
        body = ('#!/bin/sh\n'
                'case "$1" in\n'
                f'  version) echo "Hyprland {version} built from branch main" ;;\n'
                '  -j) echo "[]" ;;\n'
                'esac\n')
        fake = self.tmp / "fakes/hyprctl"
        fake.write_text(body)
        fake.chmod(0o755)

    def run_hooks(self, version, uninstall=False):
        self.fake_hyprland(version)
        manifest = (ROOT / "installer/manifest.txt").read_text().split()
        HOOK_SOURCES = "\n".join(f"source {ROOT}/installer/{n}" for n in manifest
                                 if n.startswith("hyprland_hooks/"))
        script = f"""
set -euo pipefail
CONFIG={self.tmp}/config
DATA={self.tmp}/data
LUA_MAIN="$CONFIG/hypr/hyprland.lua"
LUA_OWN="$CONFIG/hypr/loq-center.lua"
CONF="$CONFIG/hypr/userprefs.conf"
BEGIN="-- >>> loq-center >>>"
END="-- <<< loq-center <<<"
say() {{ :; }}
source {ROOT}/installer/lib/remove_hooks.sh
reload_hypr() {{ :; }}
{"remove_hooks" if uninstall else f"{HOOK_SOURCES}"}
"""
        env = {"PATH": f"{self.tmp}/fakes:/usr/bin:/bin", "HOME": str(self.tmp)}
        done = subprocess.run(["bash", "-c", script], env=env, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        return self.conf.read_text()

    def test_new_hyprland_gets_one_float_and_centre_rule(self):
        text = self.run_hooks("0.54.0")
        self.assertIn(f"windowrule = float on, center on, match:class {APP_CLASS} # loq-center", text)
        self.assertNotIn("windowrulev2", text)

    def test_old_hyprland_gets_the_v2_rules(self):
        text = self.run_hooks("0.52.1")
        self.assertIn(f"windowrulev2 = float, class:{APP_CLASS} # loq-center", text)
        self.assertIn(f"windowrulev2 = center, class:{APP_CLASS} # loq-center", text)

    def test_unknown_version_uses_the_current_syntax_and_does_not_abort(self):
        text = self.run_hooks(None)  # strict mode (set -e, pipefail) must survive "no hyprctl"
        self.assertIn("windowrule = float on, center on, match:class", text)

    def test_shortcut_autostart_and_rule_are_all_there(self):
        text = self.run_hooks("0.54.0")
        self.assertIn("exec-once = $HOME/.local/bin/loq-center --daemon # loq-center", text)
        self.assertIn("bind = SUPER SHIFT, L, exec, $HOME/.local/bin/loq-center # loq-center", text)

    def test_installing_twice_does_not_duplicate_and_uninstall_removes_everything(self):
        self.run_hooks("0.54.0")
        text = self.run_hooks("0.54.0")
        self.assertEqual(text.count("windowrule = float on"), 1)
        text = self.run_hooks("0.54.0", uninstall=True)
        self.assertEqual(text, "# my own settings\nexec-once = waybar\n")


if __name__ == "__main__":
    unittest.main()
