"""Shared set-up for the selector's theme tests."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock

from case_rgb import rgb


class ModeThemeCase(unittest.TestCase):
    """A selector over a temporary theme file; no tests of its own."""

    THEME = {"muted": (0.5, 0.5, 0.5), "accent": (1.0, 0.0, 0.0)}

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self._saved = (rgb.THEME_FILE, rgb.RGB_JSON, os.environ.get("HYDE_CACHE_HOME"))
        rgb.THEME_FILE, rgb.RGB_JSON = self.tmp / "theme.css", self.tmp / "rgb.json"
        os.environ["HYDE_CACHE_HOME"] = str(self.tmp / "hyde")
        self.write_theme("#C86432")

    def tearDown(self):
        rgb.THEME_FILE, rgb.RGB_JSON, cache = self._saved
        if cache is None:
            os.environ.pop("HYDE_CACHE_HOME", None)
        else:
            os.environ["HYDE_CACHE_HOME"] = cache

    def write_theme(self, colour):
        rgb.THEME_FILE.write_text("".join(
            f"@define-color loq_rgb{i} {colour};\n" for i in range(1, 5)))
        stat = rgb.THEME_FILE.stat()  # every write counts as newer, however fast the test runs
        os.utime(rgb.THEME_FILE, ns=(stat.st_atime_ns, stat.st_mtime_ns + 1_000_000 * self.bump()))

    def bump(self):
        self._bumps = getattr(self, "_bumps", 0) + 1
        return self._bumps

    def make(self, mode="light"):
        ui = MagicMock()
        ui.Gdk.KEY_Left, ui.Gdk.KEY_Right = 1, 2
        ui.GLib.get_monotonic_time.return_value = 0
        switch = rgb.ModeSwitch(ui, mode, lambda _m: None)
        switch.area.get_allocated_width.return_value = 308
        # No colours in the window's style: the switch uses its built-in fallbacks.
        switch.area.get_style_context.return_value.lookup_color.return_value = (False, None)
        return switch

    def light(self, switch):
        return switch._palettes(self.THEME)[1][0]  # the Light pill, first zone
