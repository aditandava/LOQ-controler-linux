"""Dashboard sub-windows: history, detail readers, conditional snapshot and updaters."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from case_meters import app


class SubWindowDetailTests(unittest.TestCase):
    def test_metric_history_rolling_and_summary(self):
        history = app.MetricHistory(limit=3)
        history.push("cpu_temp", None)
        self.assertIsNone(history.summary("cpu_temp"))
        for v in (40.0, 60.0, 50.0, 70.0):
            history.push("cpu_temp", v)
        self.assertEqual(history.series("cpu_temp"), [60.0, 50.0, 70.0])
        current, lo, avg, hi = history.summary("cpu_temp")
        self.assertEqual(current, 70.0)
        self.assertEqual(lo, 40.0)
        self.assertEqual(hi, 70.0)
        self.assertAlmostEqual(avg, 55.0)

    def test_cpu_temp_details_reads_hwmon_sorted_numerically(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            hw = root / "class/hwmon/hwmon2"
            hw.mkdir(parents=True)
            (hw / "name").write_text("coretemp")
            (hw / "temp1_input").write_text("52000")
            (hw / "temp1_label").write_text("Package id 0")
            (hw / "temp1_crit").write_text("100000")
            (hw / "temp10_input").write_text("48500")
            (hw / "temp10_label").write_text("Core 4")
            (hw / "temp2_input").write_text("50000")
            (hw / "temp2_label").write_text("Core 0")

            sensors = app.cpu_temp_details(sys_root=root)
            self.assertEqual([s["label"] for s in sensors], ["Package id 0", "Core 0", "Core 4"])
            self.assertAlmostEqual(sensors[0]["temp"], 52.0)
            self.assertAlmostEqual(sensors[0]["crit"], 100.0)

    def test_cpu_load_details_per_core_and_clocks(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            proc = root / "proc"
            sys = root / "sys"
            proc.mkdir()
            (proc / "loadavg").write_text("1.20 0.80 0.65 2/400 1234\n")
            (proc / "stat").write_text(
                "cpu  100 0 50 850 0 0 0 0\n"
                "cpu0 50 0 25 425 0 0 0 0\n"
                "cpu1 50 0 25 425 0 0 0 0\n"
            )
            for idx, mhz in ((0, 2400000), (1, 3600000)):
                d = sys / f"devices/system/cpu/cpu{idx}/cpufreq"
                d.mkdir(parents=True)
                (d / "scaling_cur_freq").write_text(str(mhz))
                (d / "scaling_governor").write_text("powersave")
            (sys / "devices/system/cpu/cpufreq").mkdir(parents=True)
            (sys / "devices/system/cpu/cpufreq/boost").write_text("1")

            state = {}
            first = app.cpu_load_details(state, proc_root=proc, sys_root=sys)
            self.assertEqual(first["cores"], [None, None])
            self.assertEqual(first["load_avg"], ["1.20", "0.80", "0.65"])
            self.assertAlmostEqual(first["avg_mhz"], 3000.0)
            self.assertAlmostEqual(first["max_mhz"], 3600.0)
            self.assertEqual(first["governor"], "powersave")
            self.assertTrue(first["boost"])

            (proc / "stat").write_text(
                "cpu  200 0 100 1050 50 0 0 0\n"
                "cpu0 130 0 45 425 0 0 0 0\n"
                "cpu1 70 0 55 625 50 0 0 0\n"
            )
            second = app.cpu_load_details(state, proc_root=proc, sys_root=sys)
            self.assertAlmostEqual(second["cores"][0], 100.0)
            self.assertAlmostEqual(second["cores"][1], 16.666666, places=3)
            self.assertAlmostEqual(second["breakdown"]["user"], 25.0)
            self.assertAlmostEqual(second["breakdown"]["system"], 12.5)
            self.assertAlmostEqual(second["breakdown"]["iowait"], 12.5)

    def test_memory_details_and_top_processes(self):
        with tempfile.TemporaryDirectory() as tmp:
            proc = Path(tmp)
            (proc / "meminfo").write_text(
                "MemTotal:       16777216 kB\n"
                "MemFree:         2097152 kB\n"
                "MemAvailable:    8388608 kB\n"
                "Buffers:          524288 kB\n"
                "Cached:          4194304 kB\n"
                "Slab:             524288 kB\n"
                "SReclaimable:    1048576 kB\n"
                "SwapTotal:       4194304 kB\n"
                "SwapFree:        3145728 kB\n"
            )
            (proc / "swaps").write_text("/dev/zram0 partition 4194300 1048576 100\n")
            p1 = proc / "101"
            p1.mkdir()
            (p1 / "statm").write_text("5000 1024 100 1 0 1 0")
            (p1 / "comm").write_text("firefox")

            mem = app.memory_details(proc_root=proc)
            self.assertAlmostEqual(mem["total"], 16.0)
            self.assertAlmostEqual(mem["used"], 8.0)
            self.assertAlmostEqual(mem["swap_total"], 4.0)
            self.assertAlmostEqual(mem["swap_used"], 1.0)
            self.assertTrue(mem["zram"])
            self.assertEqual(mem["processes"][0]["name"], "firefox")

    def test_detail_snapshot_only_reads_requested_keys(self):
        with patch.object(app, "cpu_temp_details", return_value=[{"chip": "x", "label": "y", "temp": 42.0}]) as t, \
             patch.object(app, "memory_details", return_value={"total": 16.0}) as m:
            self.assertEqual(app.detail_snapshot((), {}), {})
            t.assert_not_called()
            m.assert_not_called()

            got = app.detail_snapshot(("cpu_temp",), {})
            self.assertIn("cpu_temp", got)
            self.assertNotIn("memory", got)
            t.assert_called_once()
            m.assert_not_called()

    def test_window_has_subwindows_mixin_and_updaters_handle_missing_data(self):
        bases = {b.__name__ for b in app.Window.__mro__}
        self.assertIn("SubWindowsMixin", bases)
        self.assertTrue(callable(getattr(app.Window, "open_subwindow")))
        self.assertTrue(callable(getattr(app.Window, "update_subwindows")))

        class Fake(app.SubWindowsMixin):
            def __init__(self):
                self.Gtk = MagicMock()
                self.actions = []
                self.busy = False
                self.sys_extra = {}

            def label(self, text, style=None):
                return MagicMock()

            def visible(self, widget, show):
                pass

        fake = Fake()
        history = app.MetricHistory()
        for key, (_, updater) in fake.SUBWIN_BUILDERS.items():
            view = {
                "value": MagicMock(), "pill": MagicMock(), "summary": MagicMock(),
                "spark": MagicMock(), "fans_grid": MagicMock(), "sensors_grid": MagicMock(),
                "exec_grid": MagicMock(), "core_bars": MagicMock(), "procs_grid": MagicMock(),
                "mem_grid": MagicMock(), "hw_note": MagicMock(), "info_grid": MagicMock(),
                "charge_row": MagicMock(), "charge_note": MagicMock(),
                "idle_card": MagicMock(), "idle_row": MagicMock(), "idle_note": MagicMock(),
                "drain_grid": MagicMock(), "rate_card": MagicMock(), "rate_row": MagicMock(),
                "preset_row": MagicMock(), "action_card": MagicMock(), "profile_row": MagicMock(),
                "clk_val": MagicMock(), "clk_pill": MagicMock(),
                "clk_summary": MagicMock(), "clk_spark": MagicMock(),
            }
            getattr(fake, updater)(view, {}, history)
            view["value"].set_text.assert_called()

    def test_clickable_card_covers_whole_card_without_tooltip(self):
        class Fake(app.DashboardMixin):
            pass

        fake = Fake()
        fake.Gtk = MagicMock()
        fake.Gdk = MagicMock()
        fake.flag = MagicMock()
        fake.open_subwindow = MagicMock()
        box = MagicMock()
        event_box = fake.clickable_card("cpu_temp", box)
        event_box.set_visible_window.assert_called_once_with(False)
        event_box.set_above_child.assert_called_once_with(True)
        event_box.set_tooltip_text.assert_not_called()
        press_cb = next(call.args[1] for call in event_box.connect.call_args_list
                        if call.args[0] == "button-press-event")
        event = MagicMock(type=fake.Gdk.EventType.BUTTON_PRESS, button=1)
        self.assertIs(press_cb(event_box, event), True)
        fake.open_subwindow.assert_called_once_with("cpu_temp")


if __name__ == "__main__":
    unittest.main()
