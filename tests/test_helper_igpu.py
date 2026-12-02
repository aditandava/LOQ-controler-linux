"""The firmware "iGPU only" mode: switching, the startup step and the app's buttons."""
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from case_sysinfo import app, helper, put

METHOD = "\\_SB_.GZFD.WMAA"


class Firmware:
    """A made-up GameZone block that remembers the mode."""
    def __init__(self, support="0x3", mode=0, accept=True):
        self.support, self.mode, self.accept, self.sent = support, mode, accept, []

    def __call__(self, command):
        number, buffer = command.split()[2:]
        number, value = int(number, 16), int(buffer[1:3], 16)
        self.sent.append((number, value))
        if number == 0x3F:
            return self.support
        if number == 0x40:
            return hex(self.mode)
        if number == 0x41:
            if self.accept:
                self.mode = value
            return "0x1"  # the real laptop answered 0x1 to a change that worked
        return "0x0"

    def used(self, number):
        return [value for sent, value in self.sent if sent == number]


class Base(unittest.TestCase):
    def setUp(self):
        box = tempfile.TemporaryDirectory()
        self.addCleanup(box.cleanup)
        self.root = Path(box.name)
        self.service = self.root / "igpu.service"
        self.service.write_text("x")
        self.patch("SYS", self.root)
        self.patch("IGPU_PENDING", self.root / "pending")
        self.patch("IGPU_SERVICE", self.service)
        self.patch("IGPU_TRYING", self.root / "trying")
        mock.patch.object(helper.os, "sync").start()
        self.patch("MUX_PENDING", self.root / "mux")
        self.patch("ENVYCONTROL", str(self.root / "no-envycontrol"))
        self.patch("wmi_method", mock.Mock(return_value=METHOD))
        self.patch("mux_firmware", mock.Mock(return_value=(METHOD, "hybrid")))
        self.patch("panel_on_nvidia", mock.Mock(return_value=False))
        mock.patch.object(helper.signal, "signal").start()
        mock.patch.object(helper.time, "sleep").start()
        self.addCleanup(mock.patch.stopall)

    def patch(self, name, value):
        mock.patch.object(helper, name, value).start()

    def firmware(self, **kwargs):
        fake = Firmware(**kwargs)
        self.patch("acpi_call", fake)
        return fake


class SwitchTests(Base):
    def test_integrated_sets_firmware_without_removing_the_card(self):
        fake = self.firmware()
        helper.switch_gpu("integrated")
        self.assertEqual((fake.mode, fake.used(0x41), fake.used(0x42)), (1, [1], []))
        self.assertEqual((self.root / "pending").read_text(), "integrated\n")

    def test_hybrid_turns_the_firmware_mode_off(self):
        fake = self.firmware(mode=1)
        helper.switch_gpu("hybrid")
        self.assertEqual((fake.mode, fake.used(0x41)), (0, [0]))

    def test_a_broken_envycontrol_cannot_keep_nvidia_off(self):
        fake = self.firmware(mode=1)
        self.patch("ENVYCONTROL", str(self.service))
        self.patch("envy", mock.Mock(return_value=mock.Mock(stdout="")))
        self.patch("set_gpu", mock.Mock(side_effect=helper.Fail("envycontrol broke")))
        with self.assertRaises(helper.Fail):
            helper.switch_gpu("hybrid")
        self.assertEqual(fake.mode, 0)

    def test_hybrid_looks_for_a_missing_card(self):
        fake = self.firmware(mode=1)
        (self.root / "bus/pci").mkdir(parents=True)
        helper.switch_gpu("hybrid")
        self.assertEqual(fake.used(0x42), [0])
        self.assertEqual((self.root / "bus/pci/rescan").read_text(), "1\n")

    def test_refused_change_is_an_error_and_not_pending(self):
        self.firmware(accept=False)
        with self.assertRaises(helper.Fail):
            helper.switch_gpu("integrated")
        self.assertFalse((self.root / "pending").exists())

    def test_integrated_is_blocked_when_the_screen_needs_nvidia(self):
        fake = self.firmware()
        helper.mux_firmware.return_value = (METHOD, "dgpu")
        with self.assertRaises(helper.Fail):
            helper.switch_gpu("integrated")
        self.assertEqual(fake.used(0x41), [])

    def test_integrated_needs_the_startup_step(self):
        fake = self.firmware()
        self.service.unlink()
        with self.assertRaises(helper.Fail):
            helper.switch_gpu("integrated")
        self.assertEqual(fake.used(0x41), [])

    def test_laptops_without_the_mode_still_use_envycontrol(self):
        for support in ("0x0", "Error: AE_NOT_FOUND"):
            fake = self.firmware(support=support)
            with mock.patch.object(helper, "set_gpu") as envy:
                helper.switch_gpu("integrated")
            envy.assert_called_once_with("integrated")
            self.assertEqual(fake.used(0x41), [])

    def test_dgpu_only_is_blocked_while_integrated(self):
        self.firmware(mode=1)
        self.patch("safe_read", lambda path: "Y" if str(path).endswith("modeset") else "quiet")
        self.patch("wmi_method", mock.Mock(return_value=METHOD))
        self.assertIn("Integrated", helper.dgpu_blocker())

    def test_command_line(self):
        for argv, target in ((["gpu", "boot"], "igpu_boot"), (["watch", "igpu"], "igpu_report"),
                             (["gpu", "integrated"], "switch_gpu")):
            self.patch("HELPER_LOCK", self.root / "lock")
            with mock.patch.object(helper, target) as called:
                self.assertEqual(helper.main(["helper", *argv]), 0)
            called.assert_called_once()

    def test_find_bin_checks_sbin_paths(self):
        sbin = self.root / "usr/sbin"
        sbin.mkdir(parents=True)
        modprobe = sbin / "modprobe"
        modprobe.write_text("#!/bin/sh\n")
        modprobe.chmod(0o755)
        with mock.patch.dict(helper.CLEAN_ENV, {"PATH": f"{self.root / 'usr/bin'}:{sbin}"}):
            self.assertEqual(helper.find_bin("modprobe"), str(modprobe))

    def test_acpi_call_handles_missing_modprobe_safely(self):
        with mock.patch.object(helper, "ACPI_CALL", self.root / "missing_acpi_call"), \
                mock.patch.object(helper, "find_bin", return_value=None):
            self.assertIsNone(helper.acpi_call("test"))


class BootTests(Base):
    def setUp(self):
        super().setUp()
        self.card = self.root / "bus/pci/devices/0000:01:00.0"
        put(self.root, "bus/pci/devices/0000:01:00.0/vendor", "0x10de")
        put(self.root, "bus/pci/devices/0000:01:00.0/power/control", "on")
        self.modules = self.root / "modules"
        self.modules.write_text("nvidia_drm 1 0\nnvidia 1 0\n")
        self.patch("PROC_MODULES", self.modules)
        self.unloads = True
        self.commands = []
        self.patch("find_bin", lambda name: f"/usr/sbin/{name}")
        mock.patch.object(helper.subprocess, "run", side_effect=self.run_command).start()

    def run_command(self, command, **_):
        self.commands.append(command)
        if command[0].endswith("modprobe") and self.unloads:
            self.modules.write_text("i915 1 0\n")
        return mock.Mock(returncode=0)

    def card_leaves_when_told(self):
        fake = self.firmware(mode=1)

        def call(command):
            answer = fake(command)
            if " 0x42 " in command:
                (self.card / "vendor").unlink()
            return answer

        self.patch("acpi_call", call)
        return fake

    def test_removes_the_card_in_integrated_mode(self):
        fake = self.card_leaves_when_told()
        helper.igpu_boot()
        self.assertEqual((fake.used(0x42), fake.used(0x41)), ([1], []))
        self.assertIn(["/usr/sbin/modprobe", "-r", "nvidia_drm", "nvidia"], self.commands)
        self.assertEqual((self.card / "power/control").read_text(), "auto\n")

    def test_leaves_no_marker_behind(self):
        self.card_leaves_when_told()
        helper.igpu_boot()
        self.assertFalse((self.root / "trying").exists())

    def test_skips_after_a_removal_that_never_finished(self):
        fake = self.firmware(mode=1)
        (self.root / "trying").write_text("x")
        helper.igpu_boot()
        self.assertEqual((fake.used(0x42), self.commands), ([], []))

    def test_never_removes_a_card_another_driver_holds(self):
        fake = self.firmware(mode=1)
        put(self.root, "bus/pci/devices/0000:01:00.0/class", "0x030200")
        (self.card / "driver").mkdir()
        with self.assertRaises(helper.Fail):
            helper.igpu_boot()
        self.assertEqual(fake.used(0x42), [])

    def test_does_nothing_in_hybrid_or_auto(self):
        for mode in (0, 2):
            fake = self.firmware(mode=mode)
            helper.igpu_boot()
            self.assertEqual((fake.used(0x42), self.commands), ([], []))

    def test_never_removes_a_card_whose_driver_is_in_use(self):
        fake = self.firmware(mode=1)
        self.unloads = False
        with self.assertRaises(helper.Fail):
            helper.igpu_boot()
        self.assertEqual(fake.used(0x42), [])

    def test_leaves_the_card_when_the_screen_needs_it(self):
        fake = self.firmware(mode=1)
        helper.panel_on_nvidia.return_value = True
        helper.igpu_boot()
        self.assertEqual((fake.used(0x42), self.commands), ([], []))

    def test_gives_up_after_a_few_tries(self):
        fake = self.firmware(mode=1)
        with self.assertRaises(helper.Fail):
            helper.igpu_boot()
        self.assertEqual(len(fake.used(0x42)), helper.IGPU_TRIES)


def state(**changes):
    base = {"config": "hybrid", "dgpu": False, "present": True, "pending": None,
            "igpu": "hybrid", "igpu_pending": None}
    return {**base, **changes}


class ButtonTests(unittest.TestCase):
    def check(self, shown, current, **picks):
        self.assertEqual(app.selected_gpu(shown), current)
        for pick, kind in picks.items():
            self.assertEqual(app.gpu_action(pick, shown)[0], kind, pick)

    def test_hybrid(self):
        self.check(state(), "hybrid", integrated="igpu", hybrid="none", dgpu="mux")

    def test_integrated_running(self):
        self.check(state(igpu="integrated", present=False), "integrated",
                   integrated="none", hybrid="igpu", dgpu="blocked")

    def test_waiting_for_reboot(self):
        self.check(state(igpu="integrated", igpu_pending="integrated"), "integrated",
                   integrated="none", hybrid="igpu", dgpu="blocked")
        self.check(state(present=False, igpu_pending="hybrid"), "hybrid",
                   integrated="igpu", hybrid="none", dgpu="blocked")

    def test_bios_uma(self):
        self.check(state(present=False), "integrated", hybrid="igpu", dgpu="blocked")
        self.check(state(present=False, igpu=None), "integrated", hybrid="blocked", dgpu="blocked")

    def test_envycontrol_integrated(self):
        self.check(state(config="integrated", present=False), "integrated",
                   hybrid="envy", dgpu="blocked")

    def test_other_envycontrol_modes_warn_about_the_rebuild(self):
        for config in ("nvidia", "unknown"):
            shown = state(config=config, igpu="integrated", present=False)
            self.assertEqual(app.gpu_action("hybrid", shown)[0], "envy")

    def test_a_click_reuses_the_firmware_answer(self):
        with mock.patch.object(app, "firmware_igpu") as asked, \
                mock.patch.object(app, "gpu_mode", return_value="hybrid"):
            self.assertEqual(app.graphics_state({"igpu": "hybrid"})["igpu"], "hybrid")
        asked.assert_not_called()

    def test_without_firmware_mode(self):
        self.check(state(igpu=None), "hybrid", integrated="envy", dgpu="mux")

    def test_auto_can_be_set_to_hybrid(self):
        self.check(state(igpu="auto"), "hybrid", hybrid="igpu")

    def test_dgpu_only(self):
        self.check(state(dgpu=True), "dgpu", integrated="blocked", hybrid="mux")

    def test_firmware_answer(self):
        for answer, expected in (("integrated", "integrated"), ("unsupported", None), ("", None)):
            with mock.patch.object(app, "helper", return_value=answer):
                self.assertEqual(app.firmware_igpu(), expected)
        with mock.patch.object(app, "helper", side_effect=app.ActionError("x")):
            self.assertIsNone(app.firmware_igpu())


if __name__ == "__main__":
    unittest.main()
