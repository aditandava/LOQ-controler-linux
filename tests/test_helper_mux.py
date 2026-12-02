"""The root helper asking the firmware whether the screen can be switched."""
import unittest
from unittest import mock

from case_sysinfo import app, helper

METHOD = "\\_SB_.GZFD.WMAA"


def firmware(supported, current="0x0"):
    """A made-up acpi_call: answers the support question and the current mode."""
    def call(command):
        return supported if " 0x28 " in command else current
    return mock.patch.object(helper, "acpi_call", side_effect=call)


class HelperMuxTests(unittest.TestCase):
    def ask(self, supported, current="0x0", method=METHOD):
        with mock.patch.object(helper, "wmi_method", return_value=method), firmware(supported, current):
            return helper.mux_firmware()

    def test_models_that_answer_1_or_2_are_switchable(self):
        self.assertEqual(self.ask("0x1"), (METHOD, "hybrid"))
        self.assertEqual(self.ask("0x2"), (METHOD, "hybrid"))  # LOQ 15IRX9 (83DV)

    def test_reads_the_current_mode(self):
        self.assertEqual(self.ask("0x2", "0x1"), (METHOD, "dgpu"))
        self.assertEqual(self.ask("0x2", "0x7"), (METHOD, None))

    def test_no_switch_is_still_reported_as_none(self):
        for answer in ("0x0", "0x3", "Error: AE_NOT_FOUND", "", None):
            self.assertEqual(self.ask(answer), (None, None), answer)
        self.assertEqual(self.ask("0x2", method=None), (None, None))

    def test_the_support_question_changes_nothing(self):
        with mock.patch.object(helper, "wmi_method", return_value=METHOD), firmware("0x2") as call:
            helper.mux_firmware()
        self.assertTrue(all(" 0x2a " not in c.args[0] for c in call.call_args_list))

    def test_battery_does_not_block_dgpu_only(self):
        def sysfs(path):
            return "Y" if str(path).endswith("modeset") else "quiet"

        with mock.patch.object(helper, "on_battery", return_value=True), \
                mock.patch.object(helper, "safe_read", side_effect=sysfs), \
                mock.patch.object(helper, "ENVYCONTROL", "/nonexistent/envycontrol"):
            self.assertIsNone(helper.dgpu_blocker())


class DgpuBatteryWarningTests(unittest.TestCase):
    def dialog_text(self, ac):
        window = mock.Mock(busy=False, gpu_current={})
        window.confirm.return_value = False
        state = {"config": "hybrid", "dgpu": False, "pending": None}
        with mock.patch.object(app, "graphics_state", return_value=state), \
                mock.patch.object(app, "on_ac", return_value=ac):
            app.GpuModeMixin.ask_gpu(window, "dgpu")
        window.act.assert_not_called()  # Cancel changes nothing
        return window.confirm.call_args.args[1]

    def test_warns_on_battery(self):
        self.assertIn("You are on battery", self.dialog_text(False))

    def test_no_warning_on_charger_or_unknown_power(self):
        for ac in (True, None):
            self.assertNotIn("You are on battery", self.dialog_text(ac))


if __name__ == "__main__":
    unittest.main()
