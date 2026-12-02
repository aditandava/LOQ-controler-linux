"""What the Dashboard cards show."""
import unittest
from unittest.mock import MagicMock

from case_meters import app


class DashboardCardTests(unittest.TestCase):
    """show_stats fills each card; GTK is replaced by mocks."""

    def make(self):
        class Fake(app.RefreshMixin, app.ShowDashboardMixin):
            pass
        fake = Fake()
        fake.GLib = MagicMock()
        fake.GLib.markup_escape_text.side_effect = lambda text: text
        fake.stats = {key: (MagicMock(), MagicMock(), MagicMock())
                      for key in ("cpu_temp", "cpu_use", "memory", "battery", "watts")}
        return fake

    def test_cards_get_numbers_levels_and_pills(self):
        fake = self.make()
        fake.show_stats({"cpu_temp": 57.0, "cpu_use": 40.0, "memory": (9.0, 16.0),
                         "battery": {"capacity": 78, "status": "Discharging", "watts": 15.0,
                                     "hours": 3.12}})
        value, art, pill = fake.stats["cpu_temp"]
        self.assertIn("57", value.set_markup.call_args.args[0])
        self.assertEqual(pill.set_text.call_args.args[0], "Warm")
        self.assertAlmostEqual(art.set_reading.call_args.args[0], app.temp_level(57.0))
        self.assertEqual(fake.stats["memory"][2].set_text.call_args.args[0], "9.0 / 16.0 GiB")
        self.assertEqual(fake.stats["battery"][2].set_text.call_args.args[0], "3h 07m")
        self.assertEqual(fake.stats["watts"][2].set_text.call_args.args[0], "Discharging")
        self.assertFalse(fake.stats["watts"][1].set_reading.call_args.args[1])

    def test_missing_readings_turn_the_pictures_grey(self):
        fake = self.make()
        fake.show_stats({"cpu_temp": None, "cpu_use": None, "memory": None, "battery": None})
        for key in fake.stats:
            self.assertIsNone(fake.stats[key][1].set_reading.call_args.args[0], key)

    def test_charging_shows_on_battery_and_power(self):
        fake = self.make()
        fake.show_stats({"cpu_temp": 40.0, "cpu_use": 5.0, "memory": (4.0, 16.0),
                         "battery": {"capacity": 30, "status": "Charging", "watts": 60.0, "hours": 1.0}})
        self.assertTrue(fake.stats["battery"][1].set_reading.call_args.args[1])
        self.assertTrue(fake.stats["watts"][1].set_reading.call_args.args[1])


if __name__ == "__main__":
    unittest.main()
