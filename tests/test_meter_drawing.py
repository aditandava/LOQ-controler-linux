"""Every Dashboard picture draws in every state."""
import unittest
from unittest.mock import MagicMock

from case_meters import app


def view(level=0.5, active=True, charging=False, clock=3.7):
    v = app.MeterView()
    v.level, v.active, v.charging, v.clock, v.flow = level, active, charging, clock, clock * 1.2
    return v


class MeterDrawingTests(unittest.TestCase):
    def test_every_picture_draws_in_every_state(self):
        for kind, draw in app.METER_DRAW.items():
            width, height = app.METER_SIZE[kind]
            for level in (0.0, 0.004, 0.37, 1.0):
                for active in (True, False):
                    for charging in (False, True):
                        cr = MagicMock()
                        draw(cr, width, height, view(level, active, charging))
                        self.assertGreater(len(cr.method_calls), 5, kind)
                        self.assertEqual(len([c for c in cr.method_calls if c[0] == "save"]),
                                         len([c for c in cr.method_calls if c[0] == "restore"]),
                                         f"{kind}: save and restore must pair up")

    def test_colours_never_leave_zero_to_one(self):
        for kind, draw in app.METER_DRAW.items():
            cr = MagicMock()
            draw(cr, *app.METER_SIZE[kind], view(1.0, charging=True))
            for call in cr.set_source_rgba.call_args_list:
                self.assertEqual(len(call.args), 4)
                for part in call.args:
                    self.assertTrue(-1e-9 <= part <= 1 + 1e-9, (kind, call.args))

    def test_levels_and_words(self):
        self.assertEqual(app.temp_level(10), 0.0)
        self.assertEqual(app.temp_level(200), 1.0)
        self.assertLess(app.temp_level(50), app.temp_level(70))
        self.assertEqual([app.temp_word(t) for t in (40, 60, 80, 95)], ["Cool", "Warm", "Hot", "Very hot"])
        self.assertEqual([app.load_word(p) for p in (3, 40, 90)], ["Idle", "Steady", "Busy"])
        self.assertEqual(app.power_level(1000), 1.0)
        self.assertEqual(app.hours_text(3.12), "3h 07m")
        self.assertIsNone(app.hours_text(None))
        self.assertIsNone(app.hours_text(400))

    def test_battery_colour_turns_amber_then_red(self):
        self.assertEqual(app.battery_tint(0.05), app.METER_BATTERY_RED)
        for got, want in zip(app.battery_tint(0.9), app.METER_BATTERY_GREEN):
            self.assertAlmostEqual(got, want)
        self.assertNotEqual(app.battery_tint(0.3), app.battery_tint(0.9))

    def test_power_waves_repeat_so_they_can_scroll_for_ever(self):
        for index in range(3):
            for x in (0.0, 13.0, 77.0):
                self.assertAlmostEqual(app.power_wave(index, x), app.power_wave(index, x + app.POWER_PERIOD))
                self.assertLessEqual(abs(app.power_wave(index, x)), 1.0)
        self.assertGreater(app.power_amplitude(1.0, True), app.power_amplitude(0.1, True))
        self.assertLess(app.power_amplitude(1.0, False), app.power_amplitude(0.0, True))

    def test_the_water_rises_with_memory_use(self):
        self.assertGreater(app.memory_surface(0.1), app.memory_surface(0.9))  # smaller y is higher

    def test_widget_eases_towards_the_reading_and_stays_calm(self):
        ui = MagicMock()
        art = app.MeterArt(ui, "load")
        art.set_reading(0.8)
        for _ in range(300):
            art.step(1 / 60)
        self.assertAlmostEqual(art.view.level, 0.8, places=3)
        self.assertTrue(art.view.active)
        art.set_reading(None)
        self.assertFalse(art.view.active)
        ui.Gtk.Settings.get_default.return_value.get_property.return_value = False
        art.set_reading(0.3)  # animations off: the picture is still but correct
        self.assertFalse(art.step(0.1))
        self.assertEqual(art.view.level, 0.3)


if __name__ == "__main__":
    unittest.main()
