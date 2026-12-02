"""Time left on the battery."""
import unittest

from case_meters import app


class BatteryTimeTests(unittest.TestCase):
    def test_time_left_from_energy_and_power(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            bat = Path(tmp) / "class/power_supply/BAT0"
            bat.mkdir(parents=True)
            for name, text in {"type": "Battery", "status": "Discharging", "capacity": "78",
                               "power_now": "15000000", "energy_now": "46800000",
                               "energy_full": "60000000", "energy_full_design": "62000000"}.items():
                (bat / name).write_text(text + "\n")
            saved = app.SYS
            app.SYS = Path(tmp)
            try:
                info = app.battery_info()
            finally:
                app.SYS = saved
        self.assertAlmostEqual(info["hours"], 3.12, places=2)
        self.assertEqual(app.hours_text(info["hours"]), "3h 07m")


if __name__ == "__main__":
    unittest.main()
