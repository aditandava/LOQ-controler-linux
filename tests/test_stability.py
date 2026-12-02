"""A failure in one place must not stop the rest."""
import unittest
from unittest.mock import MagicMock

from case_meters import app


class StabilityTests(unittest.TestCase):
    """One failure must never stop the timer, a panel, or a picture that works."""

    def setUp(self):
        from unittest.mock import patch
        app.FAILURES.clear()
        self.log = patch.object(app, "log").start()
        self.addCleanup(patch.stopall)

    def test_guarded_swallows_errors_and_logs_the_first_one(self):
        def boom():
            raise RuntimeError("nope")
        for _ in range(50):
            self.assertFalse(app.guarded("boom", boom))
        self.assertEqual(self.log.call_count, 1)  # not one line a frame
        self.assertIn("RuntimeError: nope", self.log.call_args.args[0])
        self.assertTrue(app.guarded("fine", lambda: None))

    def test_guarded_limit_leaves_a_broken_call_alone(self):
        calls = []

        def boom():
            calls.append(1)
            raise ValueError

        for _ in range(20):
            app.guarded("limited", boom, limit=5)
        self.assertEqual(len(calls), 5)
        self.assertTrue(any("stopped" in c.args[0] for c in self.log.call_args_list))

    def test_a_working_call_resets_the_count(self):
        state = {"fail": True}

        def sometimes():
            if state["fail"]:
                raise ValueError

        app.guarded("flaky", sometimes)
        state["fail"] = False
        app.guarded("flaky", sometimes)
        self.assertNotIn("flaky", app.FAILURES)

    def make_host(self, wheels, arts):
        class Host(app.RefreshMixin):
            pass
        host = Host()
        host.stack = MagicMock()
        host.stack.get_visible_child_name.return_value = "dashboard"
        host.window = MagicMock()
        host.window.is_visible.return_value = True
        host.spin_last = 0.0
        host.fan_wheels, host.meter_arts = wheels, arts
        return host

    def test_spin_keeps_the_timer_and_the_other_pictures_alive(self):
        bad, good_fan, good_art = MagicMock(), MagicMock(), MagicMock()
        bad.step.side_effect = RuntimeError("broken meter")
        host = self.make_host([good_fan], [bad, good_art])
        for _ in range(10):
            self.assertIs(host.spin(), True)  # a timer that returns anything else is removed by GLib
        self.assertEqual(good_fan.step.call_count, 10)
        self.assertEqual(good_art.step.call_count, 10)
        self.assertEqual(bad.step.call_count, 5)  # given up after five failures in a row

    def test_spin_survives_even_a_broken_window(self):
        host = self.make_host([], [])
        host.stack.get_visible_child_name.side_effect = RuntimeError("window gone")
        self.assertIs(host.spin(), True)

    def test_one_failing_panel_does_not_hide_the_others(self):
        host = self.make_host([], [])
        seen = []
        for name in app.RefreshMixin.PANELS:
            setattr(host, name, lambda data, name=name: seen.append(name))
        host.show_stats = MagicMock(side_effect=KeyError("battery"))
        host.show_data({})
        self.assertEqual(seen, [n for n in app.RefreshMixin.PANELS if n != "show_stats"])
        self.assertEqual(len(app.RefreshMixin.PANELS), 13)

    def test_tick_always_returns_true(self):
        host = self.make_host([], [])
        host.load_theme = MagicMock(side_effect=OSError("disk"))
        host.refresh = MagicMock(side_effect=RuntimeError("thread"))
        self.assertIs(host.tick(), True)
        host.refresh.assert_called_once()

    def test_a_drawing_bug_never_reaches_gtk(self):
        art = app.MeterArt(MagicMock(), "temp")
        art.paint = MagicMock(side_effect=RuntimeError("bad frame"))
        for _ in range(150):  # about five seconds of frames
            self.assertIs(art.on_draw(MagicMock(), MagicMock()), False)
        self.assertEqual(self.log.call_count, 1)  # logged once, not once a frame
        wheel = app.FanWheel(MagicMock())
        wheel.paint = MagicMock(side_effect=RuntimeError("bad frame"))
        self.assertIs(wheel.on_draw(MagicMock(), MagicMock()), False)

    def test_theme_wait_is_longer_than_glibs_file_event_gap(self):
        self.assertGreaterEqual(app.THEME_SETTLE_MS, 200)


if __name__ == "__main__":
    unittest.main()
