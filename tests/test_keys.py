"""Caps Lock and Num Lock: the LEDs that show them, the helper that sends the key to the keyboard, the Display tab card."""
import struct
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from case_sysinfo import app, helper
from helpers import ROOT


def make_leds(root, **leds):
    """leds: input3_capslock=1 -> /sys/class/leds/input3::capslock/brightness."""
    for key, value in leds.items():
        folder = Path(root) / key.replace("_", "::")
        folder.mkdir(parents=True)
        (folder / "brightness").write_text(f"{value}\n")


class HelperLockTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.patch = mock.patch.object(helper, "LED_DIR", Path(self.tmp.name))
        self.patch.start()
        self.addCleanup(self.patch.stop)

    def test_state_comes_from_the_keyboard_leds(self):
        self.assertIsNone(helper.lock_state("caps"))
        make_leds(self.tmp.name, input3_capslock=0, input7_capslock=1, input3_numlock=0)
        self.assertTrue(helper.lock_state("caps"))  # any keyboard showing it on
        self.assertFalse(helper.lock_state("num"))

    def led_node(self, name):
        return Path(self.tmp.name) / name / "brightness"

    def test_no_press_when_the_lock_already_is_as_asked(self):
        make_leds(self.tmp.name, input3_capslock=1)
        with mock.patch.object(helper, "inject_key") as press:
            helper.set_lock("caps", "1")
        press.assert_not_called()

    def test_one_press_and_the_led_confirms(self):
        make_leds(self.tmp.name, input3_numlock=0)
        led = self.led_node("input3::numlock")
        nodes = [Path("/dev/input/event5")]
        with mock.patch.object(helper, "lock_devices", return_value=nodes), \
                mock.patch.object(helper, "inject_key", side_effect=lambda n, c: led.write_text("1\n") or True) as press, \
                mock.patch.object(helper.time, "sleep"):
            helper.set_lock("num", "1")
        press.assert_called_once_with(nodes[0], 69)

    def test_caps_uses_the_caps_key(self):
        make_leds(self.tmp.name, input3_capslock=1)
        led = self.led_node("input3::capslock")
        with mock.patch.object(helper, "lock_devices", return_value=[Path("/dev/input/event5")]), \
                mock.patch.object(helper, "inject_key", side_effect=lambda n, c: led.write_text("0\n") or True) as press, \
                mock.patch.object(helper.time, "sleep"):
            helper.set_lock("caps", "0")
        self.assertEqual(press.call_args.args[1], 58)

    def test_a_second_keyboard_is_tried_only_when_the_first_did_not_react(self):
        make_leds(self.tmp.name, input3_capslock=0)
        led = self.led_node("input3::capslock")
        first, second = Path("/dev/input/event3"), Path("/dev/input/event9")

        def press(node, code):
            if node == second:
                led.write_text("1\n")
            return True
        times = iter(range(1000))
        with mock.patch.object(helper, "lock_devices", return_value=[first, second]), \
                mock.patch.object(helper, "inject_key", side_effect=press) as inject, \
                mock.patch.object(helper.time, "sleep"), \
                mock.patch.object(helper.time, "monotonic", side_effect=lambda: next(times) * 0.5):
            helper.set_lock("caps", "1")
        self.assertEqual([c.args[0] for c in inject.call_args_list], [first, second])

    def test_a_working_first_keyboard_is_not_followed_by_a_second_press(self):
        make_leds(self.tmp.name, input3_capslock=0)
        led = self.led_node("input3::capslock")
        with mock.patch.object(helper, "lock_devices", return_value=[Path("/dev/input/event3"), Path("/dev/input/event9")]), \
                mock.patch.object(helper, "inject_key", side_effect=lambda n, c: led.write_text("1\n") or True) as inject, \
                mock.patch.object(helper.time, "sleep"):
            helper.set_lock("caps", "1")
        inject.assert_called_once()

    def test_a_key_that_changes_nothing_is_reported(self):
        make_leds(self.tmp.name, input3_capslock=0)
        times = iter(range(1000))
        with mock.patch.object(helper, "lock_devices", return_value=[Path("/dev/input/event3")]), \
                mock.patch.object(helper, "inject_key", return_value=True), mock.patch.object(helper.time, "sleep"), \
                mock.patch.object(helper.time, "monotonic", side_effect=lambda: next(times) * 0.5):
            with self.assertRaises(helper.Fail):
                helper.set_lock("caps", "1")

    def test_bad_input_a_lock_without_led_and_a_lock_without_device(self):
        for name, value in (("scroll", "1"), ("caps", "2"), ("caps", "on")):
            with self.assertRaises(helper.Fail):
                helper.set_lock(name, value)
        with mock.patch.object(helper, "inject_key") as press:
            with self.assertRaises(helper.Fail):  # no LED at all
                helper.set_lock("caps", "1")
            make_leds(self.tmp.name, input3_capslock=0)
            with mock.patch.object(helper, "lock_devices", return_value=[]):
                with self.assertRaises(helper.Fail):
                    helper.set_lock("caps", "1")
        press.assert_not_called()

    def test_the_event_node_is_found_next_to_the_led_and_usb_keyboards_come_last(self):
        root = Path(self.tmp.name)
        builtin = root / "devices/platform/i8042/serio0/input/input3"
        usb = root / "devices/pci/usb1/1-2/input/input20"
        for folder, event in ((builtin, "event3"), (usb, "event9")):
            (folder / f"{folder.name}::capslock").mkdir(parents=True)
            (folder / event).mkdir()
        leds = root / "class_leds"
        leds.mkdir()
        (leds / "input20::capslock").symlink_to(usb / "input20::capslock")
        (leds / "input3::capslock").symlink_to(builtin / "input3::capslock")
        with mock.patch.object(helper, "LED_DIR", leds):
            self.assertEqual(helper.lock_devices("caps"), [Path("/dev/input/event3"), Path("/dev/input/event9")])
            self.assertEqual(helper.lock_devices("num"), [])

    def test_the_key_is_written_as_press_and_release_into_the_keyboard(self):
        writes = []
        with mock.patch.object(helper.os, "open", return_value=99) as opened, mock.patch.object(helper.os, "close") as close, \
                mock.patch.object(helper.os, "write", side_effect=lambda fd, data: writes.append(data)), \
                mock.patch.object(helper.time, "sleep"):
            self.assertTrue(helper.inject_key(Path("/dev/input/event3"), 58))
        self.assertEqual(opened.call_args.args[0], Path("/dev/input/event3"))
        events = [struct.unpack("llHHi", w) for w in writes]
        self.assertEqual([(e[2], e[3], e[4]) for e in events], [(1, 58, 1), (0, 0, 0), (1, 58, 0), (0, 0, 0)])
        close.assert_called_once_with(99)

    def test_an_unwritable_device_is_false_not_a_crash_and_is_closed(self):
        with mock.patch.object(helper.os, "open", side_effect=PermissionError):
            self.assertFalse(helper.inject_key(Path("/dev/input/event3"), 58))
        with mock.patch.object(helper.os, "open", return_value=99), mock.patch.object(helper.os, "close") as close, \
                mock.patch.object(helper.os, "write", side_effect=OSError("boom")), mock.patch.object(helper.time, "sleep"):
            self.assertFalse(helper.inject_key(Path("/dev/input/event3"), 58))
        close.assert_called_once_with(99)

    def test_dispatch_and_polkit(self):
        with mock.patch.object(helper, "set_lock") as setter, mock.patch.object(helper, "exclusive"):
            self.assertEqual(helper.main(["h", "lock", "caps", "1"]), 0)
        setter.assert_called_once_with("caps", "1")
        policy = (ROOT / "src/dev.loqcenter.policy").read_text()
        block = policy.split('id="dev.loqcenter.lock"')[1].split("</action>")[0]
        self.assertIn('exec.argv1">lock<', block)
        self.assertIn("<allow_active>yes</allow_active>", block)


class AppLockTests(unittest.TestCase):
    def test_reads_the_leds(self):
        with tempfile.TemporaryDirectory() as tmp:
            make_leds(Path(tmp) / "class/leds", input3_capslock=0, input7_capslock=1, input3_numlock=0)
            with mock.patch.object(app, "SYS", Path(tmp)):
                self.assertEqual(app.key_lock_info(), {"caps": "1", "num": "0"})

    def test_a_lock_without_an_led_is_left_out(self):
        with tempfile.TemporaryDirectory() as tmp:
            make_leds(Path(tmp) / "class/leds", input3_numlock=1)
            with mock.patch.object(app, "SYS", Path(tmp)):
                self.assertEqual(app.key_lock_info(), {"num": "1"})
            with mock.patch.object(app, "SYS", Path(tmp) / "nothing"):
                self.assertEqual(app.key_lock_info(), {})

    def test_the_press_goes_through_the_helper(self):
        with mock.patch.object(app, "helper", return_value="") as call:
            message = app.set_key_lock("num", "1")
        call.assert_called_once_with("lock", "num", "1")
        self.assertEqual(message, "Num Lock: on")

    def window(self):
        window = mock.Mock()
        window.lock_rows = {"caps": (mock.Mock(), mock.Mock()), "num": (mock.Mock(), mock.Mock())}
        return window

    def test_the_card_shows_only_the_locks_this_keyboard_has(self):
        window = self.window()
        app.ShowHardwareMixin.show_locks(window, {"locks": {"caps": "1"}, "toggles": {}})
        window.visible.assert_any_call(window.lock_card, True)
        window.visible.assert_any_call(window.lock_rows["num"][0], False)
        window.lock_rows["caps"][1].update.assert_called_once_with([("1", "On"), ("0", "Off")], "1")
        window.lock_rows["num"][1].update.assert_not_called()

    def test_fn_lock_alone_still_shows_the_card_and_nothing_shows_when_there_is_nothing(self):
        window = self.window()
        app.ShowHardwareMixin.show_locks(window, {"locks": {}, "toggles": {"fn_lock": "1"}})
        window.visible.assert_any_call(window.lock_card, True)
        window = self.window()
        app.ShowHardwareMixin.show_locks(window, {"locks": {}, "toggles": {}})
        window.visible.assert_any_call(window.lock_card, False)

    def test_fn_lock_no_longer_opens_the_device_switches_card(self):
        window = mock.Mock(toggle_rows={"fn_lock": (mock.Mock(), mock.Mock()), "camera_power": (mock.Mock(), mock.Mock())})
        app.ShowHardwareMixin.show_toggles(window, {"toggles": {"fn_lock": "1"}})
        window.visible.assert_any_call(window.toggle_card, False)
        window = mock.Mock(toggle_rows={"fn_lock": (mock.Mock(), mock.Mock()), "camera_power": (mock.Mock(), mock.Mock())})
        app.ShowHardwareMixin.show_toggles(window, {"toggles": {"fn_lock": "1", "camera_power": "0"}})
        window.visible.assert_any_call(window.toggle_card, True)


if __name__ == "__main__":
    unittest.main()
