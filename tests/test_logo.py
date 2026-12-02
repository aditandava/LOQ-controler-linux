"""The LOQ mark beside the title: it draws, shows the version and opens the project page."""
import math
import re
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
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

    def test_tooltip_is_only_the_version(self):
        ui = MagicMock()
        app.LogoButton(ui)
        area = ui.Gtk.DrawingArea.return_value
        area.set_tooltip_text.assert_called_once_with(f"v{app.VERSION}")

    def test_widget_asks_for_the_press_as_well_as_the_release(self):
        ui = MagicMock()
        ui.Gdk.EventMask = SimpleNamespace(ENTER_NOTIFY_MASK=1, LEAVE_NOTIFY_MASK=2,
                                           BUTTON_PRESS_MASK=4, BUTTON_RELEASE_MASK=8)
        app.LogoButton(ui)
        mask = ui.Gtk.DrawingArea.return_value.add_events.call_args[0][0]
        self.assertEqual(mask & 12, 12)  # without the press, GTK never sends the release here

    def test_click_opens_the_repo_page_in_a_thread(self):
        ui = MagicMock()
        logo = app.LogoButton(ui)
        with patch.object(app, "page_commands", return_value=[["xdg-open", app.REPO_URL]]), \
                patch.object(app, "run_page_commands", return_value=True) as run, \
                patch.object(app.threading, "Thread") as thread:
            logo.on_release(None, MagicMock(button=1))
            thread.assert_called_once()
            thread.call_args[1]["target"]()
        run.assert_called_once_with([["xdg-open", app.REPO_URL]])
        ui.GLib.idle_add.assert_not_called()

    def test_failed_open_falls_back_to_the_address(self):
        ui = MagicMock()
        ui.Gtk.show_uri_on_window.return_value = False
        app.LogoButton(ui).page_failed()
        ui.Gtk.Clipboard.get.return_value.set_text.assert_called_once_with(app.REPO_URL, -1)
        self.assertIn(app.REPO_URL, ui.status.set_text.call_args[0][0])

    def test_commands_start_with_the_desktop_opener(self):
        with patch.object(app.shutil, "which", return_value="/usr/bin/x"), \
                patch.dict(app.os.environ, {"BROWSER": "mybrowser --new-tab %s"}):
            commands = app.page_commands()
        self.assertEqual(commands[0], ["xdg-open", app.REPO_URL])
        self.assertIn(["mybrowser", "--new-tab", app.REPO_URL], commands)
        self.assertEqual(app.REPO_URL, "https://github.com/aditandava/LOQ-controler-linux")

    def test_next_command_is_tried_when_one_fails(self):
        failing, working = MagicMock(), MagicMock()
        failing.wait.return_value = 1
        working.wait.return_value = 0
        with patch.object(app.subprocess, "Popen", side_effect=[OSError, failing, working]):
            self.assertTrue(app.run_page_commands([["a"], ["b"], ["c"]]))
        with patch.object(app.subprocess, "Popen", return_value=failing):
            self.assertFalse(app.run_page_commands([["b"]]))

    def test_other_buttons_do_nothing(self):
        ui = MagicMock()
        with patch.object(app.threading, "Thread") as thread:
            app.LogoButton(ui).on_release(None, MagicMock(button=3))
        thread.assert_not_called()


if __name__ == "__main__":
    unittest.main()
