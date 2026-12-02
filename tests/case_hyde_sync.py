"""Shared set-up for the HyDE sync tests."""
import os
import unittest
from pathlib import Path

from case_rgb import rgb


class HydeSyncCase(unittest.TestCase):
    """Settings and theme in a temporary folder, nothing sent to a keyboard; no tests of its own."""

    def setUp(self):
        import tempfile
        self.tmp = Path(tempfile.mkdtemp())
        self._saved = (rgb.RGB_JSON, rgb.THEME_FILE, rgb.send_rgb, os.environ.get("HYDE_CACHE_HOME"))
        rgb.RGB_JSON = self.tmp / "rgb.json"
        rgb.THEME_FILE = self.tmp / "theme.css"
        os.environ["HYDE_CACHE_HOME"] = str(self.tmp / "hyde")  # empty cache: only theme.css can answer
        self.sent = []
        rgb.send_rgb = lambda profile, *a, **k: self.sent.append(dict(profile)) or "sent"

    def tearDown(self):
        rgb.RGB_JSON, rgb.THEME_FILE, rgb.send_rgb, cache = self._saved
        if cache is None:
            os.environ.pop("HYDE_CACHE_HOME", None)
        else:
            os.environ["HYDE_CACHE_HOME"] = cache

    def write_theme(self, colors=("#112233", "#445566", "#778899", "#AABBCC")):
        rgb.THEME_FILE.write_text("@define-color loq_accent #FFFFFF;\n" + "".join(
            f"@define-color loq_rgb{i + 1} {c};\n" for i, c in enumerate(colors)))
