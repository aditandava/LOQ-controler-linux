"""Intel and AMD LOQ models, made up in a temporary /sys."""
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from case_sysinfo import app, helper, put

METHOD = "\\_SB_.GZFD.WMAA"
INTEL, AMD, NVIDIA = "0x8086", "0x1002", "0x10de"


class Laptop(unittest.TestCase):
    def setUp(self):
        box = tempfile.TemporaryDirectory()
        self.addCleanup(box.cleanup)
        self.root = Path(box.name)
        for program in (app, helper):
            mock.patch.object(program, "SYS", self.root).start()
        mock.patch.object(app, "PROC", self.root / "proc").start()
        mock.patch.object(helper, "CPUINFO", self.root / "proc/cpuinfo").start()
        self.cpu("13th Gen Intel(R) Core(TM) i7-13650HX")
        self.addCleanup(mock.patch.stopall)

    def cpu(self, name):
        put(self.root, "proc/cpuinfo", f"model name\t: {name}")

    def card(self, slot, vendor, kind="0x030000"):
        put(self.root, f"bus/pci/devices/{slot}/vendor", vendor)
        put(self.root, f"bus/pci/devices/{slot}/class", kind)

    def screen(self, vendor):
        put(self.root, "class/drm/card1-eDP-1/status", "connected")
        put(self.root, "class/drm/card1/device/vendor", vendor)

    def both(self):
        return app.unsupported_graphics(), helper.unsupported_graphics()


class ScreenTests(Laptop):
    def test_processor_graphics_means_hybrid_on_intel_and_amd(self):
        for vendor, mode in ((INTEL, "hybrid"), (AMD, "hybrid"), (NVIDIA, "dgpu")):
            self.screen(vendor)
            self.assertEqual(helper.panel_mode(), mode, vendor)

    def test_amd_laptop_can_switch_to_dgpu_only(self):
        self.screen(AMD)
        self.card("0000:01:00.0", NVIDIA)
        self.card("0000:06:00.0", AMD)
        sent = []

        def firmware(command):
            sent.append(command)
            return "0x0" if " 0x29 " in command and len(sent) < 3 else "0x1"

        with mock.patch.object(helper, "wmi_method", return_value=METHOD), \
                mock.patch.object(helper, "acpi_call", side_effect=firmware), \
                mock.patch.object(helper, "dgpu_blocker", return_value=None), \
                mock.patch.object(helper, "MUX_PENDING", self.root / "pending"), \
                mock.patch.object(helper.signal, "signal"):
            helper.set_mux("dgpu")
        self.assertTrue(any(" 0x2a b01000000" in command for command in sent))


class SupportTests(Laptop):
    def test_normal_laptops_are_supported(self):
        for processor_graphics in (INTEL, AMD):
            self.card("0000:00:02.0", processor_graphics)
            self.card("0000:01:00.0", NVIDIA)
            self.assertEqual(self.both(), (None, None), processor_graphics)

    def test_nvidia_switched_off_is_still_supported(self):
        self.card("0000:00:02.0", AMD)
        self.card("0000:00:1f.3", INTEL, "0x040300")  # sound is not a display
        self.assertEqual(self.both(), (None, None))

    def test_processor_without_graphics_changes_nothing(self):
        self.card("0000:01:00.0", NVIDIA)
        for name in ("AMD Ryzen 7 7435HS", "AMD Ryzen 5 7235HS"):
            self.cpu(name)
            self.assertTrue(all(self.both()), name)
            for change, mode in ((helper.set_mux, "hybrid"), (helper.switch_gpu, "hybrid")):
                with mock.patch.object(helper, "acpi_call") as firmware, \
                        self.assertRaises(helper.Fail):
                    change(mode)
                firmware.assert_not_called()

    def test_similar_amd_processors_are_supported(self):
        self.card("0000:01:00.0", NVIDIA)
        for name in ("AMD Ryzen 7 7735HS", "AMD Ryzen 7 7840HS w/ Radeon 780M", "AMD Ryzen 7 250"):
            self.cpu(name)
            self.assertEqual(self.both(), (None, None), name)

    def test_intel_arc_card_is_not_switched(self):
        self.card("0000:00:02.0", INTEL)
        self.card("0000:03:00.0", INTEL, "0x038000")
        self.assertTrue(all(self.both()))
        with self.assertRaises(helper.Fail):
            helper.switch_gpu("integrated")

    def test_buttons_explain_why(self):
        shown = {"config": None, "dgpu": True, "pending": None, "unsupported": "why"}
        for pick in app.GPU_LABELS:
            self.assertEqual(app.gpu_action(pick, shown), ("blocked", "why"))


class NoSwitchRouteTests(Laptop):
    def envy_dgpu(self):
        exe = self.root / "envycontrol"
        exe.write_text("x")
        with mock.patch.object(helper, "ENVYCONTROL", str(exe)), \
                mock.patch.object(helper, "envy_switch") as switch, \
                self.assertRaises(helper.Fail) as caught:
            helper.set_envy_dgpu()
        switch.assert_not_called()
        return str(caught.exception)

    def test_a_switch_that_cannot_be_asked_is_not_a_missing_switch(self):
        with mock.patch.object(helper, "wmi_method", return_value=METHOD), \
                mock.patch.object(helper, "acpi_call", return_value=None):
            self.assertTrue(helper.mux_unreachable())
            self.assertIn("acpi_call", self.envy_dgpu())
            with mock.patch.object(helper, "dgpu_blocker", return_value=None), \
                    mock.patch("builtins.print") as printed:
                helper.mux_report()
        self.assertIn('"supported": null', printed.call_args.args[0])
        with mock.patch.object(app, "helper", return_value='{"supported": null}'):
            self.assertIsNone(app.firmware_mux())

    def test_a_laptop_without_the_firmware_method_has_no_switch(self):
        with mock.patch.object(helper, "wmi_method", return_value=None):
            self.assertFalse(helper.mux_unreachable())

    def test_envycontrol_dgpu_only_is_refused_without_processor_graphics(self):
        self.cpu("AMD Ryzen 7 7435HS")
        self.assertIn("Nothing was changed", self.envy_dgpu())


class ProcessorCapTests(Laptop):
    def test_amd_clock_limit_is_reported_as_a_cap(self):
        policy = "devices/system/cpu/cpufreq/policy0/"
        for name, value in (("scaling_driver", "amd-pstate-epp"), ("cpuinfo_min_freq", "400000"),
                            ("cpuinfo_max_freq", "5000000"), ("scaling_max_freq", "5000000")):
            put(self.root, policy + name, value)
        with mock.patch.object(helper.time, "sleep"):
            self.assertTrue(helper._cap_cooling_cpu())
        self.assertEqual((self.root / policy / "scaling_max_freq").read_text(), "2750000\n")


class GpuCoolingCapTests(Laptop):
    def run_cap(self, query_out, query_code=0, lgc_code=0):
        self.card("0000:01:00.0", NVIDIA)
        calls = []

        def fake_nvidia_smi(*args):
            calls.append(args)
            if args and args[0].startswith("--query-supported-clocks"):
                return mock.Mock(returncode=query_code, stdout=query_out)
            return mock.Mock(returncode=lgc_code, stdout="")

        state = {}
        with mock.patch.object(helper, "nvidia_smi", side_effect=fake_nvidia_smi):
            helper._cap_cooling_gpu(state)
        return state, calls

    def test_uses_supported_clocks_when_available(self):
        state, calls = self.run_cap("1800\n915\n855\n300\n")
        self.assertTrue(state.get("nvidia_locked"))
        self.assertEqual(calls[-1], ("-lgc", "300,855"))

    def test_uses_minimum_clock_when_all_supported_clocks_exceed_900(self):
        state, calls = self.run_cap("1500\n1050\n")
        self.assertTrue(state.get("nvidia_locked"))
        self.assertEqual(calls[-1], ("-lgc", "1050,1050"))

    def test_falls_back_to_default_range_when_query_unavailable(self):
        state, calls = self.run_cap("N/A\n", query_code=1)
        self.assertTrue(state.get("nvidia_locked"))
        self.assertEqual(calls[-1], ("-lgc", "210,900"))


if __name__ == "__main__":
    unittest.main()
