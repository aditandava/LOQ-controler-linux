"""Sending the HyDE colours to the keyboard, and the sync setting."""
import unittest

from case_hyde_sync import HydeSyncCase
from case_rgb import rgb


class HydeSyncTests(HydeSyncCase):
    def test_auto_sync_is_on_by_default(self):
        self.assertTrue(rgb.load_hyde_auto())

    def test_theme_css_colours_are_read(self):
        self.write_theme()
        self.assertEqual(rgb.hyde_colors(), ["#112233", "#445566", "#778899", "#AABBCC"])

    def test_old_theme_css_without_rgb_colours_falls_back_to_accent(self):
        rgb.THEME_FILE.write_text("@define-color loq_accent #ABCDEF;\n")
        self.assertEqual(rgb.hyde_colors(), ["#ABCDEF"] * 4)

    def test_headless_sync_applies_static_theme_colours(self):
        self.write_theme()
        self.assertEqual(rgb.hyde_sync_headless(), "sent")
        self.assertEqual(self.sent, [{"colors": ["#112233", "#445566", "#778899", "#AABBCC"],
                                      "effect": "Static", "brightness": 2, "speed": 1}])

    def test_headless_sync_ignores_and_keeps_the_profiles(self):
        self.write_theme()
        profs, slot = rgb.load_state()
        profs[slot].update(effect="Off", brightness=2)
        rgb.save_state(profs, slot, hyde_brightness=1)
        before = rgb.RGB_JSON.read_text()
        rgb.hyde_sync_headless()
        self.assertEqual((self.sent[0]["effect"], self.sent[0]["brightness"]), ("Static", 1))
        self.assertEqual(rgb.RGB_JSON.read_text(), before)

    def test_headless_sync_respects_the_switch(self):
        self.write_theme()
        profs, slot = rgb.load_state()
        rgb.save_state(profs, slot, hyde_mode="off")
        rgb.hyde_sync_headless()
        self.assertEqual(self.sent, [])
        rgb.save_state(profs, slot)  # a normal save keeps the switch as it was
        self.assertFalse(rgb.load_hyde_auto())

    def test_old_on_off_setting_is_still_understood(self):
        for saved, mode in (('{"hyde_auto": true}', "light"), ('{"hyde_auto": false}', "off"),
                            ('{"hyde_mode": "dark"}', "dark"), ('{"hyde_mode": "x"}', "light"),
                            ("not json", "light")):
            rgb.RGB_JSON.write_text(saved)
            self.assertEqual(rgb.load_hyde_mode(), mode, saved)

    def test_headless_sync_in_dark_mode_sends_the_dark_colours(self):
        self.write_theme(("#C86432",) * 4)
        profs, slot = rgb.load_state()
        rgb.save_state(profs, slot, hyde_mode="dark")
        rgb.hyde_sync_headless()
        self.assertEqual(self.sent[0]["colors"], ["#B24109"] * 4)

    def test_sync_brightness_survives_a_normal_save(self):
        profs, slot = rgb.load_state()
        rgb.save_state(profs, slot, hyde_brightness=1)
        rgb.save_state(profs, slot)
        self.assertEqual(rgb.load_hyde_brightness(), 1)


if __name__ == "__main__":
    unittest.main()
