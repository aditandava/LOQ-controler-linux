"""AMD screens, laptops without a firmware screen switch, and an old envycontrol setup."""
import contextlib
import io
import os
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest import mock

from case_sysinfo import app, helper

METHOD = "\\_SB_.GZFD.WMAA"


def screen_on(root, vendor):
    """A built-in screen (eDP) on card1, driven by the given GPU vendor."""
    drm = Path(root) / "class/drm"
    (drm / "card1-eDP-1").mkdir(parents=True, exist_ok=True)
    (drm / "card1-eDP-1/status").write_text("connected\n")
    (drm / "card1/device").mkdir(parents=True, exist_ok=True)
    (drm / "card1/device/vendor").write_text(vendor + "\n")


class Base(unittest.TestCase):
    def setUp(self):
        box = tempfile.TemporaryDirectory()
        self.addCleanup(box.cleanup)
        self.root = Path(box.name)
        self.addCleanup(mock.patch.stopall)
        mock.patch.object(helper, "SYS", self.root).start()
        mock.patch.object(helper, "MUX_PENDING", self.root / "mux").start()
        mock.patch.object(helper, "HELPER_LOCK", self.root / "lock").start()
        mock.patch.object(helper, "ENVYCONTROL", str(self.root / "no-envycontrol")).start()
        mock.patch.object(helper.signal, "signal").start()

    def quietly(self, call, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            call(*args)
        return out.getvalue()


class PanelModeTests(Base):
    def test_intel_amd_and_nvidia_screens(self):
        for vendor, expected in (("0x8086", "hybrid"), ("0x1002", "hybrid"), ("0x10de", "dgpu")):
            screen_on(self.root, vendor)
            self.assertEqual(helper.panel_mode(), expected, vendor)

    def test_unknown_or_missing_screens_stay_unknown(self):
        self.assertIsNone(helper.panel_mode())  # no screen at all
        screen_on(self.root, "0x1234")
        self.assertIsNone(helper.panel_mode())


class MuxOnAmdTests(Base):
    def setUp(self):
        super().setUp()
        mock.patch.object(helper, "dgpu_blocker", return_value=None).start()

    def firmware(self, mux_after):
        """A made-up firmware: it answers the mode question and accepts every change."""
        mock.patch.object(helper, "acpi_call",
                          side_effect=lambda c: mux_after if " 0x29 " in c else "0x0").start()

    def test_dgpu_only_works_on_an_amd_screen(self):
        screen_on(self.root, "0x1002")
        mock.patch.object(helper, "mux_firmware", return_value=(METHOD, "hybrid")).start()
        self.firmware("0x1")
        text = self.quietly(helper.set_mux, "dgpu")
        self.assertIn("dGPU only requested", text)
        self.assertEqual((self.root / "mux").read_text(), "dgpu\n")

    def test_hybrid_puts_an_old_envycontrol_nvidia_setting_back(self):
        screen_on(self.root, "0x10de")
        mock.patch.object(helper, "mux_firmware", return_value=(METHOD, "dgpu")).start()
        self.firmware("0x0")
        mock.patch.object(helper, "envy_config", return_value="nvidia").start()
        with mock.patch.object(helper, "set_gpu") as envy:
            self.quietly(helper.set_mux, "hybrid")
        envy.assert_called_once_with("hybrid")

    def test_hybrid_leaves_envycontrol_alone_otherwise(self):
        screen_on(self.root, "0x10de")
        mock.patch.object(helper, "mux_firmware", return_value=(METHOD, "dgpu")).start()
        self.firmware("0x0")
        mock.patch.object(helper, "envy_config", return_value="hybrid").start()
        with mock.patch.object(helper, "set_gpu") as envy:
            self.quietly(helper.set_mux, "hybrid")
        envy.assert_not_called()


class DgpuBlockerTests(Base):
    def reads(self, modeset="Y"):
        return mock.patch.object(helper, "safe_read",
                                 side_effect=lambda p: modeset if str(p).endswith("modeset") else "quiet")

    def test_firmware_modes_are_named_correctly(self):
        mock.patch.object(helper, "igpu_method", return_value=METHOD).start()
        for mode, word in (("integrated", "Integrated"), ("auto", "Auto"), (None, "not Hybrid")):
            mock.patch.object(helper, "igpu_state", return_value=mode).start()
            with self.reads():
                self.assertIn(word, helper.dgpu_blocker(), mode)
        mock.patch.object(helper, "igpu_state", return_value="hybrid").start()
        with self.reads():
            self.assertIsNone(helper.dgpu_blocker())

    def test_the_modeset_check_can_be_skipped(self):
        mock.patch.object(helper, "igpu_method", return_value=None).start()
        with self.reads(modeset="N"):
            self.assertIn("modeset", helper.dgpu_blocker())
            self.assertIsNone(helper.dgpu_blocker(check_modeset=False))


class EnvycontrolTests(Base):
    def setUp(self):
        super().setUp()
        self.exe = self.root / "envycontrol"
        self.exe.write_text("x")
        mock.patch.object(helper, "ENVYCONTROL", str(self.exe)).start()

    def envy(self, query, code=0, out="", err=""):
        calls = []

        def call(*args):
            calls.append(args)
            if args[0] == "--query":
                return mock.Mock(stdout=query + "\n", stderr="", returncode=0)
            return mock.Mock(stdout=out, stderr=err, returncode=code)

        mock.patch.object(helper, "envy", side_effect=call).start()
        return calls

    def test_nvidia_mode_is_checked_after_it_runs(self):
        calls = self.envy("nvidia")
        self.assertIn("GPU mode set to nvidia", self.quietly(helper.envy_switch, "nvidia"))
        self.assertEqual(calls[0], ("-s", "nvidia"))

    def test_a_switch_that_did_not_stick_is_an_error(self):
        self.envy("hybrid")
        with self.assertRaises(helper.Fail) as caught:
            helper.envy_switch("nvidia")
        self.assertIn("sudo envycontrol -s hybrid", str(caught.exception))

    def test_envycontrol_errors_are_shown(self):
        self.envy("hybrid", code=1, err="ERROR: boom")
        with self.assertRaises(helper.Fail) as caught:
            helper.envy_switch("nvidia")
        self.assertIn("boom", str(caught.exception))

    def test_integrated_and_hybrid_keep_working(self):
        calls = self.envy("hybrid")
        self.quietly(helper.set_gpu, "hybrid")
        self.assertEqual(calls[0], ("-s", "hybrid", "--rtd3", "2"))
        with self.assertRaises(helper.Fail):
            helper.set_gpu("nvidia")  # not a button: dGPU only has its own action

    def test_dgpu_only_through_envycontrol(self):
        mock.patch.object(helper, "mux_firmware", return_value=(None, None)).start()
        mock.patch.object(helper, "dgpu_blocker", return_value=None).start()
        with mock.patch.object(helper, "envy_switch") as switch:
            helper.set_envy_dgpu()
        switch.assert_called_once_with("nvidia")
        helper.dgpu_blocker.assert_called_once_with(check_modeset=False)

    def test_dgpu_only_through_envycontrol_is_refused_when_unsafe(self):
        mock.patch.object(helper, "mux_firmware", return_value=(None, None)).start()
        mock.patch.object(helper, "dgpu_blocker", return_value="Blocked for a reason.").start()
        with mock.patch.object(helper, "envy_switch") as switch, self.assertRaises(helper.Fail):
            helper.set_envy_dgpu()
        switch.assert_not_called()

    def test_a_laptop_with_a_firmware_switch_does_not_use_envycontrol(self):
        mock.patch.object(helper, "mux_firmware", return_value=(METHOD, "hybrid")).start()
        with mock.patch.object(helper, "envy_switch") as switch, self.assertRaises(helper.Fail):
            helper.set_envy_dgpu()
        switch.assert_not_called()

    def test_without_envycontrol(self):
        self.exe.unlink()
        with self.assertRaises(helper.Fail):
            helper.set_envy_dgpu()

    def test_command_line(self):
        with mock.patch.object(helper, "set_envy_dgpu") as called:
            self.assertEqual(helper.main(["helper", "gpu", "nvidia"]), 0)
        called.assert_called_once_with()


def state(**changes):
    base = {"config": "hybrid", "dgpu": False, "present": True, "pending": None,
            "igpu": None, "igpu_pending": None, "mux": True}
    return {**base, **changes}


class ButtonTests(unittest.TestCase):
    def test_an_old_envycontrol_nvidia_setting_is_dgpu_only(self):
        self.assertEqual(app.selected_gpu(state(config="nvidia")), "dgpu")

    def test_other_envycontrol_answers_never_leave_the_row_empty(self):
        for config in ("unknown", None):
            self.assertEqual(app.selected_gpu(state(config=config)), "hybrid", config)
        self.assertEqual(app.selected_gpu(state(config="integrated")), "integrated")

    def test_dgpu_only_uses_the_firmware_switch_when_there_is_one(self):
        for mux in (True, None):  # None: the firmware could not be asked, so assume it has one
            self.assertEqual(app.gpu_action("dgpu", state(mux=mux))[0], "mux", mux)

    def test_dgpu_only_falls_back_to_envycontrol_without_a_switch(self):
        self.assertEqual(app.gpu_action("dgpu", state(mux=False))[0], "envy_dgpu")

    def test_dgpu_only_is_blocked_with_no_switch_and_no_envycontrol(self):
        kind, message = app.gpu_action("dgpu", state(mux=False, config=None))
        self.assertEqual((kind, message), ("blocked", app.NO_DGPU_HINT))

    def test_hybrid_still_works_on_a_laptop_without_a_switch(self):
        self.assertEqual(app.gpu_action("hybrid", state(mux=False, config="nvidia"))[0], "envy")

    def test_a_click_reuses_the_firmware_answers(self):
        with mock.patch.object(app, "firmware_igpu") as igpu, mock.patch.object(app, "firmware_mux") as mux, \
                mock.patch.object(app, "gpu_mode", return_value="hybrid"):
            shown = app.graphics_state({"igpu": "hybrid", "mux": False})
        self.assertEqual((shown["igpu"], shown["mux"]), ("hybrid", False))
        igpu.assert_not_called()
        mux.assert_not_called()

    def test_the_first_look_asks_the_firmware(self):
        with mock.patch.object(app, "firmware_igpu", return_value=None), \
                mock.patch.object(app, "firmware_mux", return_value=True) as mux, \
                mock.patch.object(app, "gpu_mode", return_value="hybrid"):
            self.assertIs(app.graphics_state()["mux"], True)
        mux.assert_called_once_with()


class FirmwareMuxTests(unittest.TestCase):
    def test_answers(self):
        for reply, expected in (('{"supported": true}', True), ('{"supported": false}', False),
                                ("not json", None), ("[1]", None), ("", None)):
            with mock.patch.object(app, "helper", return_value=reply):
                self.assertIs(app.firmware_mux(), expected, reply)

    def test_a_failing_helper_is_unknown(self):
        with mock.patch.object(app, "helper", side_effect=app.ActionError("x")):
            self.assertIsNone(app.firmware_mux())


class EnvycontrolPathTests(unittest.TestCase):
    def test_the_app_looks_where_the_helper_does(self):
        with tempfile.TemporaryDirectory() as box:
            exe = Path(box) / "envycontrol"
            with mock.patch.object(app, "ENVYCONTROL", str(exe)):
                self.assertIsNone(app.gpu_mode())  # not there
                exe.write_text("x")
                with mock.patch.object(app, "run", return_value=(0, "nvidia", "")) as ran:
                    self.assertEqual(app.gpu_mode(), "nvidia")
                self.assertEqual(ran.call_args.args[0][0], str(exe))


class DialogTests(unittest.TestCase):
    def dialog(self, mode, shown, ac=True):
        window = mock.Mock(busy=False, gpu_current={})
        window.confirm.return_value = False
        with mock.patch.object(app, "graphics_state", return_value=shown), \
                mock.patch.object(app, "on_ac", return_value=ac):
            app.GpuModeMixin.ask_gpu(window, mode)
        window.act.assert_not_called()  # Cancel changes nothing
        return window.confirm.call_args.args[1]

    def test_envycontrol_dgpu_only_explains_itself(self):
        text = self.dialog("dgpu", state(mux=False))
        self.assertIn("no firmware screen switch", text)
        self.assertIn("sudo envycontrol -s hybrid", text)
        self.assertIn("You are on battery", self.dialog("dgpu", state(mux=False), ac=False))

    def confirm_call(self, mode, shown, ac=True):
        """(body, markup) the confirm dialog was opened with."""
        window = mock.Mock(busy=False, gpu_current={})
        window.confirm.return_value = False
        with mock.patch.object(app, "graphics_state", return_value=shown), \
                mock.patch.object(app, "on_ac", return_value=ac):
            app.GpuModeMixin.ask_gpu(window, mode)
        return window.confirm.call_args.args[1], window.confirm.call_args.kwargs.get("markup", False)

    def test_a_markup_dialog_is_valid_markup(self):
        # GTK drops the whole text of a markup message that has a bare "&", so the user would
        # confirm a risky driver change without reading the warning.
        for shown in (state(mux=False), state()):
            for ac in (True, False):
                for aq in ("", "/dev/dri/card1"):
                    with self.subTest(mux=shown.get("mux"), ac=ac, aq=aq), \
                            mock.patch.dict(os.environ, {"AQ_DRM_DEVICES": aq}):
                        body, markup = self.confirm_call("dgpu", shown, ac)
                        self.assertTrue(markup)
                        ET.fromstring("<m>" + body + "</m>")  # raises on a bare "&" or "<"

    def test_the_envycontrol_recovery_command_survives_the_markup(self):
        body, _ = self.confirm_call("dgpu", state(mux=False))
        shown = ET.fromstring("<m>" + body + "</m>")
        self.assertIn("sudo envycontrol -s hybrid && sudo reboot", "".join(shown.itertext()))

    def test_plain_text_dialogs_keep_a_literal_ampersand(self):
        body, markup = self.confirm_call("hybrid", state(config="nvidia"))
        self.assertFalse(markup)
        self.assertIn("sudo envycontrol -s hybrid && sudo reboot", body)
        self.assertNotIn("&amp;", body)

    def test_hybrid_warns_when_envycontrol_is_put_back(self):
        shown = state(config="nvidia", dgpu=True)
        self.assertIn("envycontrol setting is still dGPU only", self.dialog("hybrid", shown))
        self.assertNotIn("envycontrol setting", self.dialog("hybrid", state(dgpu=True)))

    def test_the_button_is_hidden_when_nothing_can_do_it(self):
        def options(shown):
            window = mock.Mock()
            window.background = lambda _work, done: done(shown, None)
            app.GpuModeMixin.refresh_gpu_mode(window)
            return [name for name, _label in window.mode_row.update.call_args.args[0]]

        self.assertNotIn("dgpu", options(state(mux=False, config=None)))
        self.assertIn("dgpu", options(state(mux=False)))
        self.assertIn("dgpu", options(state()))


if __name__ == "__main__":
    unittest.main()
