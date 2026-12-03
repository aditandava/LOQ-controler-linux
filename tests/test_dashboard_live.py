"""The live Dashboard: counting numbers, live graphs, card edge colours and the refresh rhythm."""
import sys
import unittest
from unittest.mock import MagicMock

from case_meters import app


def ui(animations=True):
    host = MagicMock()
    host.GLib.markup_escape_text.side_effect = lambda text: text
    host.Gtk.Settings.get_default.return_value.get_property.return_value = animations
    return host


class LiveNumberTests(unittest.TestCase):
    def test_counts_to_the_new_number_and_stops(self):
        label = MagicMock()
        number = app.LiveNumber(ui(), label)
        number.set("40", "%")
        self.assertIn("40", label.set_markup.call_args.args[0])
        number.set("60", "%")
        self.assertIn("40", label.set_markup.call_args.args[0])  # not jumped yet
        for _ in range(200):
            number.step(0.016)
        self.assertIn("60", label.set_markup.call_args.args[0])
        calls = label.set_markup.call_count
        self.assertFalse(number.step(0.016))
        self.assertEqual(label.set_markup.call_count, calls)  # idle: no relayout

    def test_keeps_the_decimals_and_shows_words_at_once(self):
        label = MagicMock()
        number = app.LiveNumber(ui(), label)
        number.set("12.5", "W")
        self.assertIn("12.5", label.set_markup.call_args.args[0])
        number.set("Sleep", "")
        self.assertEqual(label.set_markup.call_args.args[0], "Sleep")
        number.set("7.0", "W")  # after words it starts from the new number
        self.assertIn("7.0", label.set_markup.call_args.args[0])

    def test_no_animations_means_no_counting(self):
        label = MagicMock()
        number = app.LiveNumber(ui(animations=False), label)
        number.set("10", "%")
        number.set("90", "%")
        self.assertIn("90", label.set_markup.call_args.args[0])


class CardStateTests(unittest.TestCase):
    def test_severity(self):
        self.assertEqual(app.card_severity("cpu_temp", 60), 0)
        self.assertEqual(app.card_severity("cpu_temp", 72), 1)
        self.assertEqual(app.card_severity("cpu_temp", 90), 2)
        self.assertEqual(app.card_severity("cpu_temp", None), 0)
        self.assertEqual(app.card_severity("battery", 10), 2)
        self.assertEqual(app.card_severity("battery", 25), 1)
        self.assertEqual(app.card_severity("battery", 10, charging=True), 0)
        self.assertEqual(app.card_severity("watts", 60, charging=True), 0)
        self.assertEqual(app.card_severity("watts", 60), 2)

    def test_live_values_survive_missing_data(self):
        self.assertEqual(set(app.live_values({}).values()), {None})
        values = app.live_values({"memory": (8.0, 16.0), "battery": {"capacity": 50, "watts": 9.0},
                                  "gpus": {"dgpu": {"load": 33.0}}})
        self.assertEqual((values["memory"], values["battery"], values["watts"], values["dgpu"]),
                         (50.0, 50, 9.0, 33.0))

    def test_show_live_feeds_graphs_and_flags_cards(self):
        class Host(app.LiveDashboardMixin):
            pass
        host = Host()
        host.metric_history = app.MetricHistory()
        host.metric_history.push("cpu_temp", 90.0)
        host.sparks = {"cpu_temp": MagicMock()}
        host.dash_boxes = {"cpu_temp": MagicMock()}
        host.flag = MagicMock()
        host.show_live({"cpu_temp": 90.0})
        host.sparks["cpu_temp"].set_series.assert_called_once_with([90.0], 1)
        host.flag.assert_any_call(host.dash_boxes["cpu_temp"], "card-hot", True)
        host.flag.assert_any_call(host.dash_boxes["cpu_temp"], "card-warm", False)

    def test_history_count_grows_with_every_reading_even_when_capped(self):
        history = app.MetricHistory(limit=3)
        for value in (1, 1, 1, 1, 1):
            history.push("x", value)
        history.push("x", None)  # no reading: not counted
        self.assertEqual((history.count("x"), len(history.series("x")), history.count("y")), (5, 3, 0))


class MiniSparkTests(unittest.TestCase):
    def make(self):
        spark = app.MiniSpark(ui(), "cpu_temp")
        spark.area.get_allocated_width.return_value = 200
        spark.area.get_allocated_height.return_value = 40
        return spark

    def test_slides_in_on_a_new_reading_and_settles(self):
        spark = self.make()
        spark.set_series([50.0, 52.0], 2)
        self.assertEqual(spark.slide, 1.0)  # the very first line just appears
        spark.set_series([50.0, 52.0, 60.0], 3)
        self.assertEqual((spark.slide, spark.before), (0.0, 52.0))
        for _ in range(100):
            spark.step(0.016)
        self.assertEqual(spark.slide, 1.0)
        spark.set_series([50.0, 52.0, 60.0], 3)  # same count: no new slide
        self.assertEqual(spark.slide, 1.0)

    def test_trend_and_bounds(self):
        spark = self.make()
        self.assertIsNone(spark.trend())
        spark.set_series([50.0, 50.0, 50.0, 50.0, 58.0], 5)
        self.assertEqual(spark.trend(), ("▲", 8.0))
        low, high = spark.bounds([50.0, 58.0])
        self.assertLessEqual(low, 50.0)
        self.assertGreaterEqual(high, 58.0)
        self.assertGreaterEqual(high - low, 12.0)
        flat = app.MiniSpark(ui(), "cpu_use")
        low, high = flat.bounds([0.0, 0.0])
        self.assertGreaterEqual(low, 0.0)

    def test_paints_without_raising_for_short_and_long_series(self):
        fake_cairo = MagicMock()
        sys.modules["cairo"] = fake_cairo
        try:
            for key in ("cpu_temp", "battery", "watts", "dgpu"):
                spark = app.MiniSpark(ui(), key)
                spark.area.get_allocated_width.return_value = 180
                spark.area.get_allocated_height.return_value = 40
                spark.area.get_style_context.return_value.get_color.return_value = MagicMock(
                    red=0.9, green=0.9, blue=0.9)
                for series in ([], [40.0], [40.0, 41.0], [float(i) for i in range(100)]):
                    spark.set_series(series, len(series))
                    spark.set_series(series + [55.0], len(series) + 1)
                    spark.paint(spark.area, MagicMock())
        finally:
            del sys.modules["cairo"]


class RhythmTests(unittest.TestCase):
    def host(self, page):
        class Host(app.RefreshMixin):
            pass
        host = Host()
        host.stack = MagicMock()
        host.stack.get_visible_child_name.return_value = page
        host.window = MagicMock()
        host.window.is_visible.return_value = True
        host.check_theme = MagicMock()
        host.refresh = MagicMock()
        return host

    def test_dashboard_is_read_every_tick_other_tabs_every_second_tick(self):
        dash = self.host("dashboard")
        for _ in range(4):
            dash.tick()
        self.assertEqual(dash.refresh.call_count, 4)
        other = self.host("system")
        for _ in range(4):
            other.tick()
        self.assertEqual(other.refresh.call_count, 2)

    def test_spin_moves_live_items_too(self):
        host = self.host("dashboard")
        host.spin_last = 0.0
        host.fan_wheels, host.meter_arts = [], []
        item = MagicMock()
        host.live_items = [item]
        host.spin()
        item.step.assert_called_once()


if __name__ == "__main__":
    unittest.main()
