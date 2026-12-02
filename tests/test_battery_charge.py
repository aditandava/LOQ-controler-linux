"""Time to full, where charging stops and the smoothed estimate."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from case_meters import app


class BatteryChargeTests(unittest.TestCase):
    def test_time_to_full_stops_where_charging_stops(self):
        bat = Path(tempfile.mkdtemp())
        for name, value in (("energy_now", 30_000_000), ("energy_full", 60_000_000)):
            (bat / name).write_text(str(value))

        def hours(stop, status="Charging"):
            app.power_samples.clear()
            return app.battery_hours(bat, status, 18_000_000, stop)

        self.assertAlmostEqual(hours(100), 30 / 18)
        self.assertAlmostEqual(hours(80), 18 / 18)  # 48 of 60 Wh
        self.assertIsNone(hours(50))  # already there, still charging: the real limit is unknown
        self.assertAlmostEqual(hours(80, "Discharging"), 30 / 18)  # no effect on time left
        app.power_samples.clear()

    def test_charge_stop_prefers_the_kernel_figure(self):
        bat = Path(tempfile.mkdtemp())
        with patch.object(app, "charge_info", lambda: {"active": "Long_Life"}):
            self.assertEqual(app.charge_stop(bat), (80, True))
            (bat / "charge_control_end_threshold").write_text("60")
            self.assertEqual(app.charge_stop(bat), (60, False))
        (bat / "charge_control_end_threshold").write_text("100")
        with patch.object(app, "charge_info", lambda: {"active": "Standard"}):
            self.assertEqual(app.charge_stop(bat), (100, False))
        with patch.object(app, "charge_info", lambda: None):
            self.assertEqual(app.charge_stop(bat), (100, False))

    def test_battery_pill_names_an_early_stop(self):
        charging = {"status": "Charging", "hours": 1.0, "stop": 80, "stop_approx": True}
        self.assertEqual(app.battery_words(charging), "1h 00m to ~80%")
        self.assertEqual(app.battery_words({**charging, "stop_approx": False}), "1h 00m to 80%")
        self.assertEqual(app.battery_words({**charging, "stop": 100}), "1h 00m")
        self.assertEqual(app.battery_words({**charging, "hours": None}), "Charging")
        self.assertEqual(app.battery_words({**charging, "status": "Discharging"}), "1h 00m")

    def test_battery_estimate_is_smoothed_and_resets_with_the_state(self):
        app.power_samples.clear()
        values = [app.smoothed_power("Discharging", watts * 1_000_000, now=i * 5.0)
                  for i, watts in enumerate((10, 20, 15))]
        self.assertAlmostEqual(values[-1], 15_000_000)
        late = app.smoothed_power("Discharging", 30_000_000, now=500.0)  # old readings dropped
        self.assertAlmostEqual(late, 30_000_000)
        self.assertAlmostEqual(app.smoothed_power("Charging", 40_000_000, now=501.0), 40_000_000)
        app.power_samples.clear()


if __name__ == "__main__":
    unittest.main()
