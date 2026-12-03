"""GPU & VRAM monitoring, mode layouts, sub-windows, and animations across all LOQ variants."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from case_meters import app


def _put(root, rel, text):
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)
    return p


def _symlink(root, rel, target_rel):
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    t = root / target_rel
    t.mkdir(parents=True, exist_ok=True)
    p.symlink_to(t)


class GpuInventoryTests(unittest.TestCase):
    def setUp(self):
        box = tempfile.TemporaryDirectory()
        self.addCleanup(box.cleanup)
        self.root = Path(box.name)

    def _add_pci_gpu(self, slot, vendor, device="0x1234", cls="0x030000", driver=None,
                     runtime="active", card=None):
        dev = self.root / f"bus/pci/devices/{slot}"
        dev.mkdir(parents=True, exist_ok=True)
        (dev / "vendor").write_text(vendor)
        (dev / "device").write_text(device)
        (dev / "class").write_text(cls)
        _put(self.root, f"bus/pci/devices/{slot}/power/runtime_status", runtime)
        if driver:
            _symlink(self.root, f"bus/pci/devices/{slot}/driver", f"bus/pci/drivers/{driver}")
        if card:
            (dev / "drm" / card).mkdir(parents=True, exist_ok=True)
            _put(self.root, f"class/drm/{card}/device/vendor", vendor)
        return dev

    def _connect_edp(self, card, vendor):
        _put(self.root, f"class/drm/{card}-eDP-1/status", "connected")
        _put(self.root, f"class/drm/{card}/device/vendor", vendor)

    def test_intel_plus_nvidia_hybrid_and_dgpu_modes(self):
        self._add_pci_gpu("0000:00:02.0", "0x8086", driver="i915", card="card1")
        self._add_pci_gpu("0000:01:00.0", "0x10de", driver="nvidia", runtime="suspended", card="card0")
        self._connect_edp("card1", "0x8086")
        inv = app.gpu_inventory(sys_root=self.root)
        self.assertEqual(inv["mode"], "hybrid")
        self.assertEqual(inv["igpu"]["vendor"], "0x8086")
        self.assertEqual(inv["dgpu"]["vendor"], "0x10de")
        self.assertFalse(inv["on_nvidia"])

        # MUX switched to dGPU-only
        _put(self.root, "class/drm/card1-eDP-1/status", "disconnected")
        self._connect_edp("card0", "0x10de")
        inv = app.gpu_inventory(sys_root=self.root)
        self.assertEqual(inv["mode"], "dgpu")
        self.assertTrue(inv["on_nvidia"])

    def test_amd_plus_nvidia_hybrid_and_igpu_only(self):
        self._add_pci_gpu("0000:06:00.0", "0x1002", driver="amdgpu", card="card1")
        self._add_pci_gpu("0000:01:00.0", "0x10de", driver="nvidia", runtime="suspended", card="card0")
        self._connect_edp("card1", "0x1002")
        inv = app.gpu_inventory(sys_root=self.root)
        self.assertEqual(inv["mode"], "hybrid")
        self.assertEqual(inv["igpu"]["vendor"], "0x1002")
        self.assertEqual(inv["dgpu"]["vendor"], "0x10de")

        # Remove dGPU (firmware iGPU-only mode)
        for p in sorted((self.root / "bus/pci/devices/0000:01:00.0").rglob("*"), reverse=True):
            if p.is_symlink() or p.is_file():
                p.unlink()
            else:
                p.rmdir()
        (self.root / "bus/pci/devices/0000:01:00.0").rmdir()
        inv = app.gpu_inventory(sys_root=self.root)
        self.assertEqual(inv["mode"], "igpu")
        self.assertIsNotNone(inv["igpu"])
        self.assertIsNone(inv["dgpu"])

    def test_dgpu_only_cpu_without_igpu_and_intel_arc(self):
        self._add_pci_gpu("0000:01:00.0", "0x10de", driver="nvidia", runtime="active", card="card0")
        inv = app.gpu_inventory(sys_root=self.root)
        self.assertEqual(inv["mode"], "dgpu")
        self.assertIsNone(inv["igpu"])
        self.assertEqual(inv["dgpu"]["vendor"], "0x10de")

        # Intel iGPU + Intel Arc dGPU
        self._add_pci_gpu("0000:00:02.0", "0x8086", driver="i915", card="card1")
        arc = self._add_pci_gpu("0000:03:00.0", "0x8086", cls="0x038000", driver="xe", card="card2")
        (arc / "mem_info_vram_total").write_text(str(6 * 1024 * 1024 * 1024))
        self._connect_edp("card1", "0x8086")
        # Clear NVIDIA for this check
        for p in sorted((self.root / "bus/pci/devices/0000:01:00.0").rglob("*"), reverse=True):
            if p.is_symlink() or p.is_file():
                p.unlink()
            else:
                p.rmdir()
        (self.root / "bus/pci/devices/0000:01:00.0").rmdir()
        inv = app.gpu_inventory(sys_root=self.root)
        self.assertEqual(inv["mode"], "hybrid")
        self.assertEqual(inv["igpu"]["slot"], "0000:00:02.0")
        self.assertEqual(inv["dgpu"]["slot"], "0000:03:00.0")


class GpuMonitorReadTests(unittest.TestCase):
    def setUp(self):
        box = tempfile.TemporaryDirectory()
        self.addCleanup(box.cleanup)
        self.root = Path(box.name)

    def test_sleeping_nvidia_gpu_is_never_woken(self):
        dev = self.root / "bus/pci/devices/0000:00:02.0"
        dev.mkdir(parents=True)
        (dev / "vendor").write_text("0x8086")
        (dev / "class").write_text("0x030000")
        _put(self.root, "bus/pci/devices/0000:00:02.0/power/runtime_status", "active")
        _put(self.root, "class/drm/card1/gt_act_freq_mhz", "450")
        (dev / "drm/card1").mkdir(parents=True)

        nv = self.root / "bus/pci/devices/0000:01:00.0"
        nv.mkdir(parents=True)
        (nv / "vendor").write_text("0x10de")
        (nv / "class").write_text("0x030000")
        _put(self.root, "bus/pci/devices/0000:01:00.0/power/runtime_status", "suspended")

        mon = app.GpuMonitor()
        with patch.object(app, "run") as run_mock:
            reading = mon.reading(detail_keys=("dgpu", "vram"), sys_root=self.root)
        run_mock.assert_not_called()
        self.assertEqual(reading["mode"], "hybrid")
        self.assertEqual(reading["dgpu"]["state"], "sleep")
        self.assertEqual(reading["vram"]["state"], "sleep")
        self.assertEqual(reading["igpu"]["clk_cur"], 450.0)

    def test_intel_rc6_and_amd_and_nvidia_telemetry(self):
        # Intel i915 two-sample rc6
        igpu = self.root / "bus/pci/devices/0000:00:02.0"
        igpu.mkdir(parents=True)
        (igpu / "vendor").write_text("0x8086")
        (igpu / "class").write_text("0x030000")
        (igpu / "drm/card1").mkdir(parents=True)
        _put(self.root, "bus/pci/devices/0000:00:02.0/power/runtime_status", "active")
        _put(self.root, "class/drm/card1/gt/gt0/rc6_residency_ms", "1000")
        _put(self.root, "class/drm/card1/gt_act_freq_mhz", "600")
        _put(self.root, "class/drm/card1/gt_RP0_freq_mhz", "1450")
        _put(self.root, "class/drm/card1/gt_RPn_freq_mhz", "300")
        _put(self.root, "class/drm/card1-eDP-1/status", "connected")
        _put(self.root, "class/drm/card1/device/vendor", "0x8086")

        mon = app.GpuMonitor()
        with patch.object(app.time, "monotonic", side_effect=[10.0, 12.0]):
            first = mon.reading(sys_root=self.root)
            self.assertIsNone(first["igpu"]["load"])
            _put(self.root, "class/drm/card1/gt/gt0/rc6_residency_ms", "2000")
            second = mon.reading(sys_root=self.root)
            self.assertAlmostEqual(second["igpu"]["load"], 50.0)
            self.assertEqual(second["igpu"]["clk_cur"], 600.0)
            self.assertEqual(second["igpu"]["clk_max"], 1450.0)

        # AMD amdgpu reader
        amd = self.root / "bus/pci/devices/0000:06:00.0"
        amd.mkdir(parents=True)
        (amd / "vendor").write_text("0x1002")
        (amd / "class").write_text("0x030000")
        _put(self.root, "bus/pci/devices/0000:06:00.0/power/runtime_status", "active")
        _put(self.root, "bus/pci/devices/0000:06:00.0/gpu_busy_percent", "37")
        _put(self.root, "bus/pci/devices/0000:06:00.0/mem_busy_percent", "22")
        _put(self.root, "bus/pci/devices/0000:06:00.0/pp_dpm_sclk", "0: 400Mhz\n1: 1800Mhz *\n2: 2700Mhz\n")
        _put(self.root, "bus/pci/devices/0000:06:00.0/pp_dpm_mclk", "0: 800Mhz *\n1: 1600Mhz\n")
        _put(self.root, "bus/pci/devices/0000:06:00.0/mem_info_vram_total", str(512 * 1048576))
        _put(self.root, "bus/pci/devices/0000:06:00.0/mem_info_vram_used", str(128 * 1048576))
        amd_res = app.read_amd_gpu({"path": amd, "vendor": "0x1002", "driver": "amdgpu", "runtime": "active"})
        self.assertEqual(amd_res["load"], 37.0)
        self.assertEqual(amd_res["clk_cur"], 1800.0)
        self.assertEqual(amd_res["clk_max"], 2700.0)
        self.assertEqual(amd_res["mem_clk_cur"], 800.0)
        self.assertAlmostEqual(amd_res["vram_free"], 384.0)

        # NVIDIA active + processes
        nv_csv = "NVIDIA GeForce RTX 4060, 65, 31, 3072, 8188, 5116, 2100, 2505, 8001, 8001, 2100, 68, 72.5, 115, P0, 4, 8, 550.54"
        pmon = "# gpu pid type fb ccpm command\n# Idx # C/G MB MB name\n0 4242 G 1800 0 cyberpunk\n"
        with patch.object(app, "run", side_effect=[(0, nv_csv, ""), (0, pmon, "")]):
            nv_res = app.read_nvidia_gpu({"path": self.root / "nv", "vendor": "0x10de", "driver": "nvidia", "runtime": "active"}, with_procs=True)
        self.assertEqual(nv_res["load"], 65.0)
        self.assertEqual(nv_res["vram_used"], 3072.0)
        self.assertEqual(nv_res["clk_cur"], 2100.0)
        self.assertEqual(nv_res["mem_clk_cur"], 8001.0)
        self.assertEqual(nv_res["processes"][0]["name"], "cyberpunk")
        self.assertEqual(nv_res["processes"][0]["mib"], 1800.0)


class GpuDashboardAndSubwindowTests(unittest.TestCase):
    def test_apply_gpu_layout_for_each_mode(self):
        class Fake(app.DashboardMixin):
            def __init__(self):
                self.dash_grid = MagicMock()
                self.dash_gpu_mode = None
                self.dash_cards = {k: MagicMock() for k in ("cpu_temp", "cpu_use", "memory", "igpu", "dgpu", "vram", "battery", "watts", "fans")}
                self.shown = {}

            def visible(self, widget, show):
                for k, v in self.dash_cards.items():
                    if v is widget:
                        self.shown[k] = show

        fake = Fake()
        fake.apply_gpu_layout("igpu")
        self.assertTrue(fake.shown["igpu"])
        self.assertFalse(fake.shown["dgpu"])
        self.assertFalse(fake.shown["vram"])

        fake.apply_gpu_layout("hybrid")
        self.assertTrue(fake.shown["igpu"])
        self.assertTrue(fake.shown["dgpu"])
        self.assertTrue(fake.shown["vram"])

        fake.apply_gpu_layout("dgpu")
        self.assertFalse(fake.shown["igpu"])
        self.assertTrue(fake.shown["dgpu"])
        self.assertTrue(fake.shown["vram"])

    def test_gpu_subwindows_and_clock_graphs_update(self):
        class Fake(app.SubWindowsMixin, app.ShowDashboardMixin, app.RefreshMixin):
            def __init__(self):
                self.Gtk = MagicMock()
                self.GLib = MagicMock()
                self.GLib.markup_escape_text.side_effect = lambda t: t
                self.actions = []
                self.busy = False
                self.sys_extra = {}
                self.metric_history = app.MetricHistory()
                self.stats = {k: (MagicMock(), MagicMock(), MagicMock())
                              for k in ("cpu_temp", "cpu_use", "memory", "igpu", "dgpu", "vram", "battery", "watts")}

            def label(self, text, style=None):
                return MagicMock()

            def visible(self, widget, show):
                pass

        fake = Fake()
        data = {
            "cpu_temp": 55.0, "cpu_use": 22.0, "memory": (8.0, 16.0),
            "battery": {"capacity": 85, "status": "Discharging", "watts": 18.0, "hours": 3.0},
            "gpus": {
                "mode": "hybrid",
                "igpu": {"state": "ok", "name": "Intel UHD", "driver": "i915", "runtime": "active",
                         "load": 14.0, "clk_cur": 550.0, "clk_max": 1450.0, "memory_note": "Shared with system RAM"},
                "dgpu": {"state": "ok", "name": "RTX 4060", "driver": "nvidia", "runtime": "active",
                         "load": 72.0, "clk_cur": 2100.0, "clk_max": 2505.0, "mem_clk_cur": 8001.0, "mem_clk_max": 8001.0,
                         "temp": 64.0, "watts": 75.0, "power_limit": 115.0, "pstate": "P0", "pcie": "Gen 4 x8",
                         "processes": [{"pid": 123, "name": "blender", "kind": "C+G", "mib": 2048.0}]},
                "vram": {"state": "ok", "name": "RTX 4060", "driver": "nvidia", "runtime": "active",
                         "used": 4096.0, "free": 4092.0, "total": 8188.0, "pct": 50.02,
                         "clk_cur": 2100.0, "clk_max": 2505.0, "mem_clk_cur": 8001.0, "mem_clk_max": 8001.0,
                         "mem_load": 38.0, "processes": [{"pid": 123, "name": "blender", "kind": "C+G", "mib": 2048.0}]},
            },
        }
        fake.show_stats(data)
        self.assertEqual(fake.metric_history.series("igpu_clk"), [550.0])
        self.assertEqual(fake.metric_history.series("dgpu_clk"), [2100.0])
        self.assertEqual(fake.metric_history.series("vram_clk"), [8001.0])
        self.assertEqual(fake.stats["dgpu"][2].set_text.call_args.args[0], "2100 MHz")
        self.assertEqual(fake.stats["vram"][2].set_text.call_args.args[0], "4.0 / 8.0 GiB")

        for key, expected_clk in (("igpu", "550 MHz"), ("dgpu", "2100 MHz"), ("vram", "8001 MHz")):
            view = {
                "value": MagicMock(), "pill": MagicMock(), "summary": MagicMock(), "spark": MagicMock(),
                "clk_val": MagicMock(), "clk_pill": MagicMock(), "clk_summary": MagicMock(), "clk_spark": MagicMock(),
                "info_grid": MagicMock(), "procs_grid": MagicMock(),
            }
            _, updater = fake.SUBWIN_BUILDERS[key]
            getattr(fake, updater)(view, data, fake.metric_history)
            view["clk_val"].set_text.assert_called_with(expected_clk)
            view["clk_spark"].set_series.assert_called()

    def test_gpu_meter_art_scales_speed_and_skips_hidden_cards(self):
        ui = MagicMock()
        for kind in ("igpu", "dgpu", "vram"):
            art = app.MeterArt(ui, kind)
            art.set_reading(0.0)
            art.step(0.1)
            low_flow = art.view.flow
            art2 = app.MeterArt(ui, kind)
            art2.set_reading(1.0)
            art2.view.level = 1.0
            art2.step(0.1)
            self.assertGreater(art2.view.flow, low_flow, kind)


if __name__ == "__main__":
    unittest.main()
