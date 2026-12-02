"""The System tab itself."""
import unittest
from unittest.mock import MagicMock

from case_sysinfo import app


class SystemTabTests(unittest.TestCase):
    def make(self):
        class Host(app.WidgetsMixin, app.SystemMixin):
            pass
        host = Host()
        host.Gtk, host.Gdk = MagicMock(), MagicMock()
        host.actions, host.busy = [], False
        host.sys_box = MagicMock()
        host.sys_box.get_children.return_value = []
        host.sys_report = [("Machine", [("Model", "LOQ")]), ("Memory", [("RAM", "16 GiB")])]
        host.sys_extra = {}
        host.say = MagicMock()
        return host

    def test_render_merges_rows_read_on_request(self):
        host = self.make()
        host.sys_extra["modules"] = ("Memory", [("DIMM A", "16 GB DDR5")])
        host.sys_extra["nvidia"] = ("Graphics", [("NVIDIA GPU", "RTX")])
        host.render_system()
        self.assertEqual([t for t, _ in host.sys_all], ["Machine", "Memory", "Graphics"])
        self.assertEqual(host.sys_all[1][1], [("RAM", "16 GiB"), ("DIMM A", "16 GB DDR5")])
        self.assertEqual(host.sys_report[1][1], [("RAM", "16 GiB")])  # the base report is left alone

    def test_copy_report_puts_the_text_on_the_clipboard(self):
        host = self.make()
        host.render_system()
        host.copy_report()
        text = host.Gtk.Clipboard.get.return_value.set_text.call_args.args[0]
        self.assertIn("Model: LOQ", text)
        self.assertIn("== Memory ==", text)

    def test_window_has_the_system_tab(self):
        self.assertIn("SystemMixin", {b.__name__ for b in app.Window.__mro__})
        self.assertEqual(app.TAB_SCENES["system"], "system")


if __name__ == "__main__":
    unittest.main()
