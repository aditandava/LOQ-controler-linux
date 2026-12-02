"""The window takes on a new theme and tells the plugins."""
import unittest

from case_theme_follow import ThemeFollowCase


class HydeThemeFollowTests(ThemeFollowCase):
    """The window follows HyDE's new theme.css at once instead of at the next 2 s tick."""

    def test_load_theme_says_whether_it_applied_something_new(self):
        self.write("#112233")
        self.assertTrue(self.host.load_theme())
        self.assertFalse(self.host.load_theme())  # same file: nothing to do
        self.write("#445566")
        self.assertTrue(self.host.load_theme())
        self.assertIn(b"#445566", self.host.provider.load_from_data.call_args[0][0])

    def test_plugins_are_told_and_one_failing_plugin_does_not_stop_the_rest(self):
        heard = []
        self.host.on_theme_change(lambda: 1 / 0)
        self.host.on_theme_change(lambda: heard.append("second"))
        self.host.notify_theme()
        self.assertEqual(heard, ["second"])

    def test_settling_reloads_the_style_then_tells_the_plugins(self):
        order = []
        self.host.load_theme = lambda: order.append("style")
        self.host.on_theme_change(lambda: order.append("plugin"))
        self.assertFalse(self.host.theme_settled())
        self.assertEqual(order, ["style", "plugin"])
        self.assertIsNone(self.host.theme_wait)


if __name__ == "__main__":
    unittest.main()
