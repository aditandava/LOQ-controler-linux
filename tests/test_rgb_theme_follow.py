"""The RGB tab following a new theme."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock

from case_rgb import rgb


class ThemeFollowTests(unittest.TestCase):
    """The tab asks LOQ Center to tell it about new themes; older versions are polled."""

    def make(self, ui):
        tab = type("Tab", (rgb.RefreshUIMixin,), {})()
        tab.ui, tab.mode_switch, tab._refresh_ui = ui, MagicMock(), MagicMock()
        tab.mode_switch.mode = "light"
        return tab

    def test_new_loq_center_calls_the_tab_back(self):
        ui = MagicMock()
        tab = self.make(ui)
        tab._follow_theme()
        ui.on_theme_change.assert_called_once_with(tab._theme_changed)
        ui.GLib.timeout_add.assert_not_called()

    def test_older_loq_center_is_polled_once_a_second(self):
        ui = MagicMock(spec=["GLib"])  # has no on_theme_change
        tab = self.make(ui)
        tab._follow_theme()
        self.assertEqual(ui.GLib.timeout_add.call_args[0][0], 1000)

    def test_poll_reacts_only_to_a_changed_file(self):
        tmp = Path(tempfile.mkdtemp())
        saved = rgb.THEME_FILE, rgb.RGB_JSON
        rgb.THEME_FILE, rgb.RGB_JSON = tmp / "theme.css", tmp / "rgb.json"
        try:
            tab = self.make(MagicMock(spec=["GLib"]))
            tab._theme_changed = MagicMock()
            tab._follow_theme()
            self.assertTrue(tab._theme_poll())  # keeps running
            tab._theme_changed.assert_not_called()
            rgb.THEME_FILE.write_text("@define-color loq_accent #FFFFFF;\n")
            self.assertTrue(tab._theme_poll())
            self.assertEqual(tab._theme_changed.call_count, 1)
            tab._theme_poll()
            self.assertEqual(tab._theme_changed.call_count, 1)  # not again for the same write
        finally:
            rgb.THEME_FILE, rgb.RGB_JSON = saved

    def test_new_theme_recolours_the_switch(self):
        tab = self.make(MagicMock())
        saved = rgb.load_hyde_mode
        rgb.load_hyde_mode = lambda: "light"
        try:
            tab._theme_changed()
        finally:
            rgb.load_hyde_mode = saved
        tab.mode_switch.reload_colours.assert_called_once_with(force=True)
        tab._refresh_ui.assert_not_called()

    def test_a_mode_changed_elsewhere_updates_the_whole_tab(self):
        tab = self.make(MagicMock())
        saved = rgb.load_hyde_mode
        rgb.load_hyde_mode = lambda: "dark"  # the file says dark, the switch shows light
        try:
            tab._theme_changed()
        finally:
            rgb.load_hyde_mode = saved
        tab._refresh_ui.assert_called_once_with()
        tab.mode_switch.reload_colours.assert_called_once_with(force=True)

    def test_tab_starts_following_the_theme(self):
        import inspect
        self.assertIn("_follow_theme()", inspect.getsource(rgb.RGBTab.__init__))


if __name__ == "__main__":
    unittest.main()
