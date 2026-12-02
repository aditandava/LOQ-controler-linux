"""The selector fading into a new theme."""
import unittest

from case_mode_theme import ModeThemeCase
from case_rgb import rgb


class ModeSwitchThemeTests(ModeThemeCase):
    """The switch takes on a new HyDE theme at once, with a fade, and without a reload."""

    def test_colours_change_without_reopening(self):
        switch = self.make()
        before = self.light(switch)
        self.write_theme("#3264C8")
        switch.reload_colours()
        self.assertEqual(switch.fade, 0.0)  # starts fading in
        self.assertEqual(switch.ui.GLib.timeout_add.call_count, 1)
        self.assertEqual(self.light(switch), before)  # the first frame still shows the old colours
        for _frame in range(60):  # a bit under a second of frames
            switch.step(1 / 60)
        self.assertEqual(switch.fade, 1.0)
        self.assertNotEqual(self.light(switch), before)
        self.assertEqual(self.light(switch), tuple(v / 255 for v in (0x32, 0x64, 0xC8)))

    def test_fade_passes_through_the_colours_in_between(self):
        switch = self.make()
        old = self.light(switch)
        self.write_theme("#3264C8")
        switch.reload_colours()
        switch.step(rgb.MODE_FADE_SECONDS / 2)
        middle = self.light(switch)
        new = tuple(v / 255 for v in (0x32, 0x64, 0xC8))
        for low, mid, high in zip(old, middle, new):
            self.assertTrue(min(low, high) <= mid <= max(low, high))
        self.assertNotEqual(middle, old)
        self.assertNotEqual(middle, new)

    def test_a_second_theme_starts_from_what_is_on_screen(self):
        switch = self.make()
        self.write_theme("#3264C8")
        switch.reload_colours()
        switch.step(rgb.MODE_FADE_SECONDS / 2)
        shown = self.light(switch)
        self.write_theme("#64C832")
        switch.reload_colours()
        self.assertEqual(switch.fade, 0.0)
        self.assertEqual(self.light(switch), shown)  # no jump back to the first theme

    def test_unchanged_theme_is_not_read_again(self):
        switch = self.make()
        calls = []
        real = rgb.hyde_shades
        rgb.hyde_shades = lambda: calls.append(1) or real()
        try:
            for _ in range(5):
                switch.reload_colours()  # what every style change does
            self.assertEqual(calls, [])
            switch.reload_colours(force=True)  # the file watcher: it says the file was written
            self.assertEqual(len(calls), 1)
            self.assertEqual(switch.fade, 1.0)  # same colours: nothing to fade
            self.assertEqual(switch.ui.GLib.timeout_add.call_count, 0)
        finally:
            rgb.hyde_shades = real

    def test_no_fade_when_the_desktop_turns_animations_off(self):
        switch = self.make()
        switch.ui.Gtk.Settings.get_default.return_value.get_property.return_value = False
        self.write_theme("#3264C8")
        switch.reload_colours()
        self.assertEqual(switch.fade, 1.0)
        self.assertEqual(switch.ui.GLib.timeout_add.call_count, 0)
        self.assertEqual(self.light(switch), tuple(v / 255 for v in (0x32, 0x64, 0xC8)))

    def test_slide_and_fade_share_one_timer(self):
        switch = self.make("off")
        switch.set_mode("dark")
        self.write_theme("#3264C8")
        switch.reload_colours()
        self.assertEqual(switch.ui.GLib.timeout_add.call_count, 1)
        for _ in range(60):
            switch.step(1 / 60)
        self.assertEqual((switch.edges, switch.fade), ((2, 3), 1.0))
        self.assertEqual(switch.mode, "dark")

    def test_palettes_blend(self):
        a = [[(0.0, 0.0, 0.0)] * 2]
        b = [[(1.0, 0.5, 0.0)] * 2]
        self.assertEqual(rgb.mix_palettes(a, b, 0.0), a)
        self.assertEqual(rgb.mix_palettes(a, b, 1.0), b)
        self.assertEqual(rgb.mix_palettes(a, b, 0.5), [[(0.5, 0.25, 0.0)] * 2])


if __name__ == "__main__":
    unittest.main()
