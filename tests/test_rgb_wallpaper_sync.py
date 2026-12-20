"""Wallpaper sync: colours from a picture, and leaving HyDE's own theme.css alone."""
import os
import time
import unittest

from PIL import Image

from case_hyde_sync import HydeSyncCase
from case_rgb import rgb


class WallpaperSyncTests(HydeSyncCase):
    def picture(self, name, colours):
        """A picture made of vertical stripes."""
        path = self.tmp / name
        image = Image.new("RGB", (80, 40))
        stripe = 80 // len(colours)
        for i, colour in enumerate(colours):
            image.paste(colour, (i * stripe, 0, (i + 1) * stripe, 40))
        image.save(path)
        return path

    def test_four_colours_become_four_zones(self):
        path = self.picture("a.png", [(220, 30, 30), (30, 200, 40), (30, 60, 220), (220, 200, 30)])
        palette = rgb.wallpaper_palette(rgb.wallpaper_pixels(path))
        self.assertEqual(len(palette["zones"]), 4)
        self.assertEqual(len({bright for bright, _deep in palette["zones"]}), 4)

    def test_grey_picture_stays_grey(self):
        path = self.picture("g.png", [(90, 90, 90), (160, 160, 160)])
        palette = rgb.wallpaper_palette(rgb.wallpaper_pixels(path))
        for bright, deep in palette["zones"]:
            self.assertTrue(rgb.is_grey(bright) and rgb.is_grey(deep))

    def test_generated_theme_is_read_back_by_the_keyboard_sync(self):
        path = self.picture("b.png", [(220, 30, 30), (30, 60, 220)])
        self.assertEqual(rgb.wallpaper_sync_once(path, force=True), "sent")
        self.assertIn(rgb.GENERATED_MARK, rgb.THEME_FILE.read_text())
        self.assertEqual(len(self.sent[-1]["colors"]), 4)
        self.assertEqual(self.sent[-1]["effect"], "Static")

    def test_dark_mode_gives_richer_colours_than_light(self):
        path = self.picture("c.png", [(220, 30, 30), (30, 200, 40), (30, 60, 220), (220, 200, 30)])
        rgb.RGB_JSON.write_text('{"hyde_mode": "light"}')
        rgb.wallpaper_sync_once(path, force=True)
        light = self.sent[-1]["colors"]
        rgb.RGB_JSON.write_text('{"hyde_mode": "dark"}')
        rgb.wallpaper_sync_once(path, force=True)
        self.assertNotEqual(light, self.sent[-1]["colors"])

    def test_a_theme_newer_than_the_wallpaper_is_not_replaced(self):
        # What HyDE does: it writes theme.css after the change and runs the sync itself.
        path = self.picture("d.png", [(220, 30, 30)])
        self.write_theme()
        before = rgb.THEME_FILE.read_text()
        rgb.wallpaper_sync_once(path, changed_at=time.time() - 10)
        self.assertEqual(rgb.THEME_FILE.read_text(), before)
        self.assertEqual(self.sent[-1]["colors"], ["#112233", "#445566", "#778899", "#AABBCC"])

    def test_a_theme_older_than_the_wallpaper_is_replaced(self):
        path = self.picture("e.png", [(220, 30, 30)])
        self.write_theme()
        os.utime(rgb.THEME_FILE, (time.time() - 100, time.time() - 100))
        rgb.wallpaper_sync_once(path, changed_at=time.time() - 5)
        self.assertIn(rgb.GENERATED_MARK, rgb.THEME_FILE.read_text())

    def test_off_does_nothing(self):
        rgb.RGB_JSON.write_text('{"hyde_mode": "off"}')
        path = self.picture("f.png", [(220, 30, 30)])
        rgb.wallpaper_sync_once(path, force=True)
        self.assertEqual(self.sent, [])
        self.assertFalse(rgb.THEME_FILE.exists())

    def test_wallpaper_hint_file_and_swww_output(self):
        path = self.picture("h.png", [(10, 200, 200)])
        saved = rgb.WALLPAPER_HINT
        rgb.WALLPAPER_HINT = self.tmp / "hint"
        rgb.WALLPAPER_HINT.write_text(f"{path}\n")
        try:
            self.assertEqual(rgb.current_wallpaper(), path)
        finally:
            rgb.WALLPAPER_HINT = saved

    def test_check_time_is_saved_kept_and_limited_to_the_offered_values(self):
        self.assertEqual(rgb.load_watch_seconds(), 2)  # default
        rgb.save_state(rgb.load_state()[0], watch_seconds=5)
        self.assertEqual(rgb.load_watch_seconds(), 5)
        rgb.save_state(rgb.load_state()[0], hyde_mode="dark")  # saving something else keeps it
        self.assertEqual(rgb.load_watch_seconds(), 5)
        rgb.RGB_JSON.write_text('{"watch_seconds": 3}')  # not an offered value
        self.assertEqual(rgb.load_watch_seconds(), 2)

    def test_the_check_time_is_only_for_systems_without_hyde(self):
        saved = rgb.CONFIG_DIR
        rgb.CONFIG_DIR = self.tmp
        try:
            self.assertFalse(rgb.hyde_installed())
            (self.tmp / "hyde").mkdir()
            self.assertTrue(rgb.hyde_installed())
        finally:
            rgb.CONFIG_DIR = saved


if __name__ == "__main__":
    unittest.main()
