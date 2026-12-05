"""What closing the lid and the power button do: the root helper writing the logind file, and the Power tab card."""
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from case_sysinfo import app, helper
from helpers import ROOT


def done(stdout="", code=0, stderr=""):
    return subprocess.CompletedProcess([], code, stdout, stderr)


def busctl(battery="suspend", ac="suspend", docked="ignore", button="poweroff"):
    return "\n".join(f's "{v}"' for v in (battery, ac, docked, button)) + "\n"


class FakeLogind:
    """A made-up systemd-logind: SIGHUP makes it read the drop-in, like the real one."""

    def __init__(self, path, battery="suspend", ac="suspend", button="poweroff", obey=True):
        self.path, self.obey, self.calls = path, obey, []
        self.state = {"battery": battery, "ac": ac, "button": button}

    def tool(self, name, *args, **_):
        self.calls.append((name, *args))
        if name == "busctl" and args[0] == "get-property":
            return done("".join(f's "{self.state[k]}"\n' for k in ("battery", "ac", "button")))
        if name == "systemctl" and "HUP" in args:
            if self.obey and self.path.exists():
                keys = dict(line.split("=") for line in self.path.read_text().splitlines() if "=" in line)
                self.state = {"battery": keys["HandleLidSwitch"], "ac": keys["HandleLidSwitchExternalPower"],
                              "button": keys["HandlePowerKey"]}
            elif self.obey:
                self.state = {"battery": "suspend", "ac": "suspend", "button": "poweroff"}
            return done()
        return done(code=1)


class HelperLidTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "logind.conf.d" / "90-loq-center-lid.conf"

    def change(self, source, action, **logind):
        fake = FakeLogind(self.path, **logind)
        with mock.patch.object(helper, "LID_DROPIN", self.path), \
                mock.patch.object(helper, "logind_tool", side_effect=fake.tool), \
                mock.patch.object(helper, "LOGIND_DIRS", (str(self.path.parent),)), \
                mock.patch.object(helper.time, "sleep"):
            helper.set_lid(source, action)
        return fake

    def test_power_off_on_battery_keeps_the_charger_setting(self):
        fake = self.change("battery", "poweroff", ac="hibernate")
        text = self.path.read_text()
        self.assertIn("[Login]", text)
        self.assertIn("HandleLidSwitch=poweroff\n", text)
        self.assertIn("HandleLidSwitchExternalPower=hibernate\n", text)
        self.assertIn("HandlePowerKey=poweroff\n", text)  # pinned at what it was
        self.assertIn(("systemctl", "kill", "-s", "HUP", "systemd-logind"), fake.calls)
        self.assertEqual(self.path.stat().st_mode & 0o777, 0o644)

    def test_charger_setting_leaves_the_battery_one(self):
        self.change("ac", "ignore", battery="poweroff")
        text = self.path.read_text()
        self.assertIn("HandleLidSwitch=poweroff\n", text)
        self.assertIn("HandleLidSwitchExternalPower=ignore\n", text)

    def test_the_power_button_is_set_without_touching_the_lid(self):
        self.change("button", "suspend", battery="poweroff", ac="ignore")
        text = self.path.read_text()
        self.assertIn("HandlePowerKey=suspend\n", text)
        self.assertIn("HandleLidSwitch=poweroff\n", text)
        self.assertIn("HandleLidSwitchExternalPower=ignore\n", text)

    def test_no_temp_file_is_left_behind(self):
        self.change("battery", "poweroff")
        self.assertEqual([p.name for p in self.path.parent.iterdir()], [self.path.name])

    def test_only_the_four_actions_and_two_sources_exist(self):
        for source, action in (("dock", "poweroff"), ("battery", "reboot"), ("battery", "poweroff\n[Login]"),
                               ("ac", "")):
            with self.assertRaises(helper.Fail):
                self.change(source, action)
        self.assertFalse(self.path.exists())

    def test_hibernate_is_refused_when_the_machine_cannot(self):
        fake = FakeLogind(self.path)
        with mock.patch.object(helper, "LID_DROPIN", self.path), \
                mock.patch.object(helper, "logind_tool", side_effect=fake.tool):  # CanHibernate -> code 1
            with self.assertRaises(helper.Fail):
                helper.set_lid("battery", "hibernate")
        self.assertFalse(self.path.exists())

    def test_a_change_logind_never_shows_is_undone_and_names_the_other_file(self):
        self.path.parent.mkdir(parents=True)
        other = self.path.parent / "10-mine.conf"
        other.write_text("[Login]\nHandleLidSwitch=ignore\n")
        self.path.write_text("[Login]\nHandleLidSwitch=suspend\nHandleLidSwitchExternalPower=suspend\n")
        before = self.path.read_text()
        times = iter(range(1000))
        with mock.patch.object(helper.time, "monotonic", side_effect=lambda: next(times) * 0.5):
            with self.assertRaises(helper.Fail) as err:
                self.change("battery", "poweroff", obey=False)
        self.assertIn("10-mine.conf", str(err.exception))
        self.assertEqual(self.path.read_text(), before)

    def test_a_first_change_that_fails_leaves_no_file(self):
        times = iter(range(1000))
        with mock.patch.object(helper.time, "monotonic", side_effect=lambda: next(times) * 0.5):
            with self.assertRaises(helper.Fail):
                self.change("ac", "poweroff", obey=False)
        self.assertFalse(self.path.exists())

    def test_a_logind_that_cannot_be_reloaded_changes_nothing(self):
        fake = FakeLogind(self.path)
        real = fake.tool
        fake.tool = lambda name, *a, **k: done(code=1, stderr="no") if name == "systemctl" else real(name, *a, **k)
        with mock.patch.object(helper, "LID_DROPIN", self.path), \
                mock.patch.object(helper, "logind_tool", side_effect=fake.tool):
            with self.assertRaises(helper.Fail):
                helper.set_lid("battery", "poweroff")
        self.assertFalse(self.path.exists())

    def test_reading_logind(self):
        with mock.patch.object(helper, "logind_tool", return_value=done('s "poweroff"\ns "ignore"\ns "suspend"\n')):
            self.assertEqual(helper.lid_read(), {"battery": "poweroff", "ac": "ignore", "button": "suspend"})
        for bad in (done("", 1), done('s "poweroff"\n'), done("garbage")):
            with mock.patch.object(helper, "logind_tool", return_value=bad):
                self.assertIsNone(helper.lid_read())

    def test_the_action_is_on_the_whitelist(self):
        with mock.patch.object(helper, "set_lid") as setter, mock.patch.object(helper, "exclusive"):
            self.assertEqual(helper.main(["h", "lid", "battery", "poweroff"]), 0)
        setter.assert_called_once_with("battery", "poweroff")
        with mock.patch.object(helper, "set_lid", side_effect=helper.Fail("no")), mock.patch.object(helper, "exclusive"):
            self.assertEqual(helper.main(["h", "lid", "battery", "poweroff"]), 3)

    def test_the_polkit_rule_matches_the_helper_argument(self):
        policy = (ROOT / "src/dev.loqcenter.policy").read_text()
        block = policy.split('id="dev.loqcenter.lid"')[1].split("</action>")[0]
        self.assertIn('exec.argv1">lid<', block)
        self.assertIn("<allow_active>auth_admin_keep</allow_active>", block)


class AppLidTests(unittest.TestCase):
    def info(self, out=None, code=0, lid=True, hibernate=True, hypr=None, have=True):
        out = busctl() if out is None else out
        slow = {"hibernate": hibernate, "hypr": hypr}
        with mock.patch.object(app, "have", return_value=have), mock.patch.object(app, "has_lid", return_value=lid), \
                mock.patch.object(app, "run", return_value=(code, out, "")), \
                mock.patch.object(app, "lid_slow_facts", return_value=slow):
            return app.lid_info()

    def test_reads_both_sources(self):
        info = self.info(busctl("poweroff", "suspend", button="hibernate"))
        self.assertEqual((info["battery"], info["ac"], info["button"]), ("poweroff", "suspend", "hibernate"))
        self.assertEqual([v for v, _ in info["options"]], ["suspend", "poweroff", "hibernate", "ignore"])

    def test_hidden_without_a_lid_logind_or_an_answer(self):
        self.assertIsNone(self.info(lid=False))
        self.assertIsNone(self.info(have=False))
        self.assertIsNone(self.info(code=1))
        self.assertIsNone(self.info(out="nonsense"))

    def test_hibernate_button_only_when_the_machine_can(self):
        self.assertNotIn("hibernate", [v for v, _ in self.info(hibernate=False)["options"]])
        self.assertIn("hibernate", [v for v, _ in self.info(busctl("hibernate"), hibernate=False)["options"]])

    def test_a_value_set_elsewhere_highlights_nothing_and_is_explained(self):
        info = self.info(busctl("suspend-then-hibernate", "lock", button="reboot"))
        self.assertIsNone(info["button"])
        self.assertIn("Power button pressed is set to Restart", info["note"])
        self.assertIsNone(info["battery"])
        self.assertIsNone(info["ac"])
        self.assertIn("Sleep, then hibernate", info["note"])
        self.assertIn("Lock only", info["note"])

    def test_the_note_warns_about_the_risky_choices_and_about_hyprland(self):
        note = self.info(busctl("poweroff", "ignore"), hypr="binds.conf")["note"]
        self.assertIn("save your work", note)
        self.assertIn("get hot", note)
        self.assertIn("binds.conf", note)
        self.assertIn("external screen connected: Do nothing", note)
        plain = self.info()["note"]
        self.assertNotIn("save your work", plain)
        self.assertNotIn("Hyprland", plain)

    def test_hyprland_lid_rule_is_found_and_comments_are_not(self):
        with tempfile.TemporaryDirectory() as tmp:
            hypr = Path(tmp) / "hypr"
            hypr.mkdir()
            (hypr / "a.conf").write_text("# bindl = , switch:on:Lid Switch, exec, x\nbind = SUPER, Q, exec, kitty\n")
            with mock.patch.dict(app.os.environ, {"XDG_CONFIG_HOME": tmp}):
                self.assertIsNone(app.hyprland_lid_rule())
                (hypr / "b.conf").write_text("bindl = , switch:on:Lid Switch, exec, hyprctl dispatch dpms off\n")
                self.assertEqual(app.hyprland_lid_rule(), "b.conf")

    def press(self, source, action, shown=None, confirm=True, busy=False):
        window = mock.Mock(busy=busy, last_data={"lid": shown or {"battery": "suspend", "ac": "suspend"}})
        window.confirm.return_value = confirm
        app.PowerMixin.ask_lid(window, source, action)
        return window

    def test_power_off_asks_first_and_cancel_changes_nothing(self):
        window = self.press("battery", "poweroff", confirm=False)
        window.confirm.assert_called_once()
        window.act.assert_not_called()
        window = self.press("battery", "poweroff")
        window.act.assert_called_once()

    def test_sleep_needs_no_question_and_the_same_choice_does_nothing(self):
        window = self.press("ac", "suspend", shown={"battery": "poweroff", "ac": "ignore"})
        window.confirm.assert_not_called()
        window.act.assert_called_once()
        self.assertFalse(self.press("ac", "suspend").act.called)  # already Sleep
        self.assertFalse(self.press("ac", "poweroff", busy=True).act.called)

    def test_the_power_button_needs_no_question_even_for_power_off(self):
        window = self.press("button", "poweroff", shown={"battery": "suspend", "ac": "suspend", "button": "suspend"})
        window.confirm.assert_not_called()
        window.act.assert_called_once()

    def test_the_action_goes_through_the_helper(self):
        with mock.patch.object(app, "helper", return_value="") as call:
            message = app.set_lid_action("ac", "poweroff")
        call.assert_called_once_with("lid", "ac", "poweroff")
        self.assertIn("Power off", message)


if __name__ == "__main__":
    unittest.main()
