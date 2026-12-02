"""Watching the theme and settings files for changes."""
import unittest
from unittest.mock import MagicMock

from case_theme_follow import ThemeFollowCase, app


class ThemeWatchTests(ThemeFollowCase):
    def test_only_theme_and_settings_files_are_watched(self):
        def event(name, other=None):
            made = MagicMock()
            made.get_basename.return_value = name
            return made, (None if other is None else self.other(other))

        self.host.on_theme_file(None, *event("hypr.conf"), 0)
        self.host.on_theme_file(None, *event("look.png"), 0)
        self.host.GLib.timeout_add.assert_not_called()
        self.host.on_theme_file(None, *event("theme.css"), 0)
        self.assertEqual(self.host.GLib.timeout_add.call_args[0][0], app.THEME_SETTLE_MS)
        self.host.on_theme_file(None, *event("rgb.json"), 0)
        self.assertEqual(self.host.GLib.timeout_add.call_count, 2)
        # A file swapped in by rename shows up as the other file of the event.
        self.host.on_theme_file(None, *event("theme.css.tmp", "theme.css"), 0)
        self.assertEqual(self.host.GLib.timeout_add.call_count, 3)

    @staticmethod
    def other(name):
        made = MagicMock()
        made.get_basename.return_value = name
        return made

    def test_a_burst_of_writes_is_one_reload(self):
        made = MagicMock()
        made.get_basename.return_value = "theme.css"
        for _ in range(5):
            self.host.on_theme_file(None, made, None, 0)
        self.assertEqual(self.host.GLib.timeout_add.call_count, 5)
        self.assertEqual(self.host.GLib.source_remove.call_count, 4)  # only the last one runs

    def test_a_real_file_monitor_sees_hyde_rewrite_the_file(self):
        try:
            from gi.repository import GLib
            from gi.repository import Gio  # noqa: F401
        except (ImportError, ValueError):
            self.skipTest("GLib is not available here")
        self.write("#111111")
        self.host.GLib = GLib
        seen = []
        self.host.load_theme = lambda: seen.append("style") or True
        self.host.on_theme_change(lambda: seen.append("plugin"))
        self.host.watch_theme()
        self.assertIsNotNone(self.host.theme_monitor)
        loop = GLib.MainLoop()

        def rewrite():  # what HyDE does: empty the file, then write it in two pieces
            with open(app.THEME_FILE, "w") as out:
                out.write("@define-color loq_accent #222222;\n")
                out.flush()
                out.write("@define-color loq_bg #333333;\n")
            return False

        GLib.timeout_add(50, rewrite)
        GLib.timeout_add(1200, loop.quit)
        loop.run()
        self.assertEqual(seen, ["style", "plugin"])  # once, after the writing was done


if __name__ == "__main__":
    unittest.main()
