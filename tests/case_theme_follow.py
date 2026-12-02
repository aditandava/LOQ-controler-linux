"""Shared set-up for the tests about following HyDE's theme."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock

from helpers import load

app = load("src/loq-center", "loq_center_app_theme")


class ThemeFollowCase(unittest.TestCase):
    """A theme file in a temporary folder and a bare ThemeMixin host; no tests of its own."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self._saved = app.THEME_FILE, app.load_look, app.prepare_scenes
        app.THEME_FILE = self.tmp / "theme.css"
        app.load_look = lambda: {"background": "plain", "picture": None}
        self.host = type("Host", (app.ThemeMixin,), {})()
        self.host.theme_stamp, self.host.theme_listeners = None, []
        self.host.theme_wait, self.host.provider, self.host.GLib = None, MagicMock(), MagicMock()
        self.host.scenes_on = False

    def tearDown(self):
        app.THEME_FILE, app.load_look, app.prepare_scenes = self._saved

    def write(self, accent):
        app.THEME_FILE.write_text(f"@define-color loq_accent {accent};\n")
        stat = app.THEME_FILE.stat()
        os.utime(app.THEME_FILE, ns=(stat.st_atime_ns, stat.st_mtime_ns + 1_000_000))
