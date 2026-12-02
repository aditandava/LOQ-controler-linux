"""The Off / Light / Dark selector: sliding and input."""
import unittest
from unittest.mock import MagicMock

from case_rgb import rgb


class ModeSwitchTests(unittest.TestCase):
    def make(self, mode="off"):
        ui = MagicMock()
        ui.Gdk.KEY_Left, ui.Gdk.KEY_Right = 1, 2
        ui.GLib.get_monotonic_time.return_value = 0
        picked = []
        switch = rgb.ModeSwitch(ui, mode, picked.append)
        switch.area.get_allocated_width.return_value = 308  # three segments of 100
        return switch, picked

    def test_pill_stretches_and_lands_on_the_target(self):
        left, right = rgb.pill_edges((0, 1), (2, 3), 0.4)
        self.assertGreater(right - left, 1.3)
        self.assertEqual(rgb.pill_edges((0, 1), (2, 3), 1.0), (2, 3))
        self.assertEqual(rgb.pill_edges((2, 3), (0, 1), 1.0), (0, 1))
        for step in range(101):
            for start, goal in (((0, 1), (2, 3)), ((2, 3), (0, 1)), ((0.2, 2.6), (0, 1))):
                left, right = rgb.pill_edges(start, goal, step / 100)
                self.assertGreaterEqual(right - left, 0.79)

    def test_slide_runs_one_timer_and_finishes(self):
        switch, _ = self.make()
        switch.set_mode("light")
        switch.set_mode("dark")  # changed mind halfway
        self.assertEqual(switch.ui.GLib.timeout_add.call_count, 1)
        for _frame in range(40):
            switch.step(1 / 60)
        self.assertEqual(switch.edges, (2, 3))
        self.assertFalse(switch._tick())
        self.assertIsNone(switch.timer)

    def test_click_and_arrow_keys_pick_a_mode(self):
        switch, picked = self.make("light")
        switch.on_click(None, MagicMock(button=1, x=250))
        switch.on_click(None, MagicMock(button=1, x=150))  # already selected
        switch.on_click(None, MagicMock(button=3, x=20))   # not the main button
        switch.on_key(None, MagicMock(keyval=1))
        self.assertEqual(picked, ["dark", "off"])
        self.assertFalse(switch.on_key(None, MagicMock(keyval=99)))


if __name__ == "__main__":
    unittest.main()
