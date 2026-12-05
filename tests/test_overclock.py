"""NVIDIA clock offsets: the root helper (against a made-up NVML) and the Graphics tab card."""
import io
import json
import re
import unittest
from contextlib import redirect_stdout
from unittest import mock

from case_sysinfo import app, helper
from helpers import ROOT


class FakeLib:
    """A made-up libnvidia-ml. With drop=True the driver forgets the offsets when the last session ends
    unless persistence mode is on, like the real one."""

    def __init__(self, gpc=0, mem=0, persistence=0, ranges=None, drop=True, fail=None, lacks=()):
        self.state = {"gpc": gpc, "mem": mem}
        self.persistence, self.drop, self.fail, self.lacks = persistence, drop, fail or {}, set(lacks)
        self.ranges = ranges or {"gpc": (-200, 300), "mem": (-500, 1000)}
        self.sessions = self.shutdowns = 0
        self.sets = []

    def __getattr__(self, name):
        if not name.startswith("nvml") or name in self.lacks:
            raise AttributeError(name)
        return lambda *args: self.dispatch(name, args)

    def dispatch(self, name, args):
        if name in self.fail:
            return self.fail[name]
        if name == "nvmlInit_v2":
            self.sessions += 1
        elif name == "nvmlShutdown":
            self.sessions -= 1
            self.shutdowns += 1
            if self.sessions == 0 and self.drop and not self.persistence:
                self.state = {"gpc": 0, "mem": 0}
        elif name == "nvmlDeviceGetPersistenceMode":
            args[1]._obj.value = self.persistence
        elif name == "nvmlDeviceSetPersistenceMode":
            self.persistence = args[1].value
        else:
            found = re.fullmatch(r"nvmlDevice(Get|Set)(Gpc|Mem)Clk(MinMax)?VfOffset", name)
            if found:
                verb, axis, ranged = found.group(1), found.group(2).lower(), found.group(3)
                if ranged:
                    args[1]._obj.value, args[2]._obj.value = self.ranges[axis]
                elif verb == "Get":
                    args[1]._obj.value = self.state[axis]
                else:
                    self.state[axis] = args[1].value
                    self.sets.append((axis, args[1].value))
        return 0


class HelperOverclockTests(unittest.TestCase):
    def run_helper(self, fn, lib, *args):
        out = io.StringIO()
        with mock.patch.object(helper.ctypes, "CDLL", return_value=lib), mock.patch.object(helper.time, "sleep"), \
                redirect_stdout(out):
            fn(*args)
        return out.getvalue()

    def test_a_good_overclock_is_applied_kept_awake_and_survives(self):
        lib = FakeLib()
        text = self.run_helper(helper.set_overclock, lib, "100", "200")
        self.assertEqual(lib.state, {"gpc": 100, "mem": 200})
        self.assertEqual(lib.persistence, 1)
        self.assertIn("+100", text)
        self.assertEqual(lib.sessions, 0)  # every session was closed

    def test_stock_puts_the_offsets_and_persistence_back(self):
        lib = FakeLib(gpc=100, mem=200, persistence=1)
        self.run_helper(helper.set_overclock, lib, "0", "0")
        self.assertEqual(lib.state, {"gpc": 0, "mem": 0})
        self.assertEqual(lib.persistence, 0)

    def test_numbers_are_checked_before_the_driver_is_touched(self):
        for gpc, mem in (("x", "0"), ("100", "1.5"), ("251", "0"), ("0", "-501"), ("", "0"), ("100;ls", "0")):
            lib = FakeLib()
            with self.assertRaises(helper.Fail):
                self.run_helper(helper.set_overclock, lib, gpc, mem)
            self.assertEqual(lib.sets, [])
            self.assertEqual(lib.shutdowns, 0)  # not even opened

    def test_a_narrower_driver_range_refuses_and_changes_nothing(self):
        lib = FakeLib(ranges={"gpc": (-50, 100), "mem": (0, 0)})
        with self.assertRaises(helper.Fail) as err:
            self.run_helper(helper.set_overclock, lib, "150", "0")
        self.assertIn("-50 and 100", str(err.exception))
        self.assertEqual(lib.sets, [])
        self.assertEqual(lib.sessions, 0)

    def test_a_refused_value_puts_the_old_offsets_back(self):
        lib = FakeLib(gpc=50, drop=False, fail={"nvmlDeviceSetMemClkVfOffset": 2})
        with self.assertRaises(helper.Fail) as err:
            self.run_helper(helper.set_overclock, lib, "100", "200")
        self.assertIn("refused", str(err.exception))
        self.assertEqual(lib.state["gpc"], 50)
        self.assertEqual(lib.sessions, 0)

    def test_offsets_the_driver_drops_are_reported(self):
        lib = FakeLib(fail={"nvmlDeviceSetPersistenceMode": 3})  # cannot keep the GPU awake
        with self.assertRaises(helper.Fail) as err:
            self.run_helper(helper.set_overclock, lib, "100", "0")
        self.assertIn("dropped", str(err.exception))

    def test_an_old_driver_and_a_missing_library_are_clear(self):
        lib = FakeLib(lacks=("nvmlDeviceGetGpcClkVfOffset",))
        with self.assertRaises(helper.Fail) as err:
            self.run_helper(helper.read_overclock, lib)
        self.assertIn("555", str(err.exception))
        self.assertEqual(lib.sessions, 0)
        with mock.patch.object(helper.ctypes, "CDLL", side_effect=OSError):
            with self.assertRaises(helper.Fail) as err:
                helper.read_overclock()
        self.assertIn("libnvidia-ml", str(err.exception))

    def test_no_gpu_closes_the_library(self):
        lib = FakeLib(fail={"nvmlDeviceGetHandleByIndex_v2": 15})
        with self.assertRaises(helper.Fail) as err:
            self.run_helper(helper.read_overclock, lib)
        self.assertIn("switched off", str(err.exception))
        self.assertEqual(lib.sessions, 0)

    def test_reading_prints_offsets_ranges_and_persistence(self):
        lib = FakeLib(gpc=100, mem=0, persistence=1)
        info = json.loads(self.run_helper(helper.read_overclock, lib))
        self.assertEqual(info["gpc"], {"offset": 100, "min": -200, "max": 300})
        self.assertEqual(info["mem"], {"offset": 0, "min": -500, "max": 1000})
        self.assertIs(info["persistence"], True)

    def test_dispatch_and_polkit(self):
        with mock.patch.object(helper, "set_overclock") as setter, mock.patch.object(helper, "exclusive"):
            self.assertEqual(helper.main(["h", "oc", "100", "200"]), 0)
        setter.assert_called_once_with("100", "200")
        with mock.patch.object(helper, "read_overclock") as reader:
            self.assertEqual(helper.main(["h", "oc-read"]), 0)
        reader.assert_called_once()
        policy = (ROOT / "src/dev.loqcenter.policy").read_text()
        write = policy.split('id="dev.loqcenter.oc"')[1].split("</action>")[0]
        self.assertIn('exec.argv1">oc<', write)
        self.assertIn("<allow_active>auth_admin_keep</allow_active>", write)
        read = policy.split('id="dev.loqcenter.oc-read"')[1].split("</action>")[0]
        self.assertIn('exec.argv1">oc-read<', read)


INFO = {"gpc": {"offset": 0, "min": -200, "max": 300}, "mem": {"offset": 0, "min": -500, "max": 1000},
        "persistence": False}


class AppOverclockTests(unittest.TestCase):
    def test_reading_goes_through_the_helper_and_is_checked(self):
        with mock.patch.object(app, "helper", return_value=json.dumps(INFO)) as call:
            self.assertEqual(app.read_overclock()["gpc"]["max"], 300)
        call.assert_called_once_with("oc-read")
        for bad in ("not json", "{}", json.dumps({"gpc": 1, "mem": 2})):
            with mock.patch.object(app, "helper", return_value=bad):
                with self.assertRaises(app.ActionError):
                    app.read_overclock()

    def test_setting_goes_through_the_helper(self):
        with mock.patch.object(app, "helper", return_value="") as call:
            self.assertIn("+100", app.set_overclock(100, 200))
        call.assert_called_once_with("oc", "100", "200")
        with mock.patch.object(app, "helper", return_value=""):
            self.assertIn("stock", app.set_overclock(0, 0))

    def test_buttons_stay_inside_the_driver_range_and_show_a_custom_value(self):
        info = {"gpc": {"offset": 75, "min": -100, "max": 120}, "mem": {"offset": 0, "min": 0, "max": 150}}
        gpc = [v for v, _ in app.oc_options("gpc", info, 75)]
        self.assertEqual(gpc, [0, 50, 75, 100])  # 150 and 200 are above the range; 75 is the current value
        self.assertEqual([v for v, _ in app.oc_options("mem", info, 0)], [0, 100])
        self.assertEqual(dict(app.oc_options("gpc", info, 75))[0], "Stock")

    def test_summary_names_what_is_set_and_the_range(self):
        text = app.oc_summary(dict(INFO, persistence=True))
        self.assertIn("GPU +0 MHz", text)
        self.assertIn("-200 to +300", text)
        self.assertIn("kept awake", text)

    def window(self, picked=None, current=None, busy=False, confirm=True):
        info = {"gpc": {"offset": 0}, "mem": {"offset": 0}}
        for axis, value in (current or {}).items():
            info[axis]["offset"] = value
        window = mock.Mock(busy=busy, oc_info=info, oc_pick=picked or {"gpc": 0, "mem": 0})
        window.confirm.return_value = confirm
        return window

    def test_an_overclock_asks_first_and_cancel_changes_nothing(self):
        window = self.window({"gpc": 100, "mem": 0}, confirm=False)
        app.OverclockMixin.apply_oc(window)
        window.confirm.assert_called_once()
        window.act.assert_not_called()
        window = self.window({"gpc": 100, "mem": 0})
        app.OverclockMixin.apply_oc(window)
        window.act.assert_called_once()

    def test_lowering_needs_no_question_and_the_same_values_do_nothing(self):
        window = self.window({"gpc": -50, "mem": 0})
        app.OverclockMixin.apply_oc(window)
        window.confirm.assert_not_called()
        window.act.assert_called_once()
        window = self.window({"gpc": 100, "mem": 0}, current={"gpc": 100})
        app.OverclockMixin.apply_oc(window)
        window.act.assert_not_called()
        self.assertFalse(self.window({"gpc": 100, "mem": 0}, busy=True).act.called)

    def test_back_to_stock_needs_no_question(self):
        window = self.window({"gpc": 100, "mem": 200}, current={"gpc": 100, "mem": 200})
        app.OverclockMixin.reset_oc(window)
        window.confirm.assert_not_called()
        window.act.assert_called_once()
        self.assertEqual(window.oc_pick, {"gpc": 0, "mem": 0})


if __name__ == "__main__":
    unittest.main()
