"""A damaged rgb.json must not stop the RGB tab from loading."""
import json
import unittest

from case_hyde_sync import HydeSyncCase
from case_rgb import rgb

DEFAULT_COLOURS = ["#FF0000", "#00FF00", "#0000FF", "#FF00FF"]


class DamagedStateTests(HydeSyncCase):
    def assert_defaults(self):
        profs, slot = rgb.load_state()
        self.assertEqual(slot, 0)
        self.assertEqual(len(profs), 4)
        for p in profs:
            self.assertEqual(p["colors"], DEFAULT_COLOURS)
            self.assertEqual(p["effect"], "Static")

    def test_a_file_that_is_not_an_object_gives_the_defaults(self):
        for text in ("[]", "[1, 2]", '"text"', "42", "null", "true"):
            with self.subTest(text=text):
                rgb.RGB_JSON.write_text(text)
                self.assert_defaults()

    def test_unreadable_json_gives_the_defaults(self):
        for text in ("", "{", "not json", '{"profiles": [}'):
            with self.subTest(text=text):
                rgb.RGB_JSON.write_text(text)
                self.assert_defaults()

    def test_wrongly_shaped_fields_give_the_defaults(self):
        for data in ({"profiles": {"a": 1}}, {"profiles": 7}, {"profiles": "x"},
                     {"profiles": [1, "x", None]}, {"active": [1]}, {"active": "two"}):
            with self.subTest(data=data):
                rgb.RGB_JSON.write_text(json.dumps(data))
                self.assert_defaults()

    def test_an_infinite_active_slot_gives_the_defaults(self):
        rgb.RGB_JSON.write_text('{"active": Infinity, "profiles": []}')
        self.assert_defaults()

    def test_every_profile_always_has_four_valid_colours(self):
        for colours in ("abc", [1, 2], ["zz"], ["#12345"], ["#GGGGGG", None, 5, []],
                        [], None, 7, {"a": 1}):
            with self.subTest(colours=colours):
                p = rgb._copy_profile({"colors": colours})
                self.assertEqual(len(p["colors"]), 4)
                for hx in p["colors"]:
                    self.assertRegex(hx, r"^#[0-9A-Fa-f]{6}$")
                    rgb.contrast_fg(hx)  # what the tab draws with: must not raise

    def test_good_colours_are_kept_and_only_bad_ones_are_replaced(self):
        p = rgb._copy_profile({"colors": ["#112233", "nope", "#aabbcc"]})
        self.assertEqual(p["colors"], ["#112233", "#00FF00", "#aabbcc", "#FF00FF"])

    def test_a_good_file_still_loads_as_saved(self):
        profs, _ = rgb.load_state()
        profs[2].update(effect="Breath", speed=3, colors=["#010203"] * 4)
        rgb.save_state(profs, 2)
        again, slot = rgb.load_state()
        self.assertEqual(slot, 2)
        self.assertEqual(again[2]["effect"], "Breath")
        self.assertEqual(again[2]["colors"], ["#010203"] * 4)


class AtomicSaveTests(HydeSyncCase):
    def test_saving_leaves_no_temporary_file_and_valid_json(self):
        profs, slot = rgb.load_state()
        rgb.save_state(profs, slot)
        self.assertEqual(sorted(p.name for p in self.tmp.iterdir() if p.name.startswith("rgb")),
                         ["rgb.json"])
        self.assertEqual(json.loads(rgb.RGB_JSON.read_text())["active"], 0)

    def test_a_failed_write_keeps_the_old_file(self):
        profs, slot = rgb.load_state()
        rgb.save_state(profs, slot)
        before = rgb.RGB_JSON.read_text()

        class Boom(Exception):
            pass

        real = json.dumps
        rgb.json.dumps = lambda *a, **k: (_ for _ in ()).throw(Boom())
        try:
            with self.assertRaises(Boom):
                rgb.save_state(profs, slot)
        finally:
            rgb.json.dumps = real
        self.assertEqual(rgb.RGB_JSON.read_text(), before)


if __name__ == "__main__":
    unittest.main()
