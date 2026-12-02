"""The LOQ mark beside the title: it draws, shows the version and opens the project page."""
import math
import re
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from case_meters import app

ROOT = Path(__file__).resolve().parent.parent


class LogoTests(unittest.TestCase):
    def test_draws_without_a_background_tile(self):
        cr = MagicMock()
        with patch.dict(sys.modules, {"cairo": MagicMock()}):
            app.draw_logo(cr, 34)
        names = [c[0] for c in cr.method_calls]
        self.assertEqual(names.count("save"), names.count("restore"))
        self.assertEqual(names.count("push_group"), names.count("pop_group_to_source"))
        self.assertEqual(names.count("arc"), 6)  # three sections, glow, dot and its ring
        self.assertNotIn("rectangle", names)  # no rounded tile behind it
        cr.paint_with_alpha.assert_called_once_with(1.0)

    def test_sections_match_the_icon_file(self):
        svg = (ROOT / "icon/loq-center.svg").read_text(encoding="utf-8")
        paths = re.findall(r'<path d="M([\d.]+) ([\d.]+) A150 150 0 0 1 ([\d.]+) ([\d.]+)"', svg)
        self.assertEqual(len(paths), len(app.LOGO_ARCS))
        for (x1, y1, x2, y2), (start, end, _light, _dark) in zip(paths, app.LOGO_ARCS):
            for (x, y), angle in (((x1, y1), start), ((x2, y2), end)):
                self.assertAlmostEqual(256 + 150 * math.cos(math.radians(angle)), float(x), delta=0.1)
                self.assertAlmostEqual(256 + 150 * math.sin(math.radians(angle)), float(y), delta=0.1)

    def test_tooltip_has_the_version_and_click_opens_the_repo(self):
        ui = MagicMock()
        ui.Gtk.show_uri_on_window.return_value = True
        logo = app.LogoButton(ui)
        ui.Gtk.DrawingArea.return_value.set_tooltip_text.assert_called_once()
        self.assertIn(f"v{app.VERSION}", ui.Gtk.DrawingArea.return_value.set_tooltip_text.call_args[0][0])
        logo.on_release(None, MagicMock(button=1))
        self.assertEqual(ui.Gtk.show_uri_on_window.call_args[0][1], app.REPO_URL)
        self.assertEqual(app.REPO_URL, "https://github.com/aditandava/LOQ-controler-linux")

    def test_other_buttons_do_nothing(self):
        ui = MagicMock()
        app.LogoButton(ui).on_release(None, MagicMock(button=3))
        ui.Gtk.show_uri_on_window.assert_not_called()


if __name__ == "__main__":
    unittest.main()
