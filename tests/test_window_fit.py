"""The window fits the screen it opens on."""
import unittest
from unittest.mock import MagicMock, patch

from case_meters import app


class WindowFitTests(unittest.TestCase):
    def test_size_fits_the_usable_screen(self):
        self.assertEqual(app.window_size(1920, 1080), (880, 760))   # a big screen: the usual size
        self.assertEqual(app.window_size(1366, 768), (880, 668))    # a small laptop screen: shorter
        self.assertEqual(app.window_size(1024, 600), (880, 500))
        self.assertEqual(app.window_size(500, 300), (560, 480))     # never absurdly small

    def make(self, area=None, broken=False):
        class Host(app.Window):
            def __init__(self):
                pass
        host = Host()
        host.Gtk, host.Gdk = MagicMock(), MagicMock()
        host.window = MagicMock()
        monitor = host.Gdk.Display.get_default.return_value.get_primary_monitor.return_value
        if broken:
            host.Gdk.Display.get_default.return_value = None
        elif area:
            monitor.get_workarea.return_value = MagicMock(width=area[0], height=area[1])
        return host

    def test_window_opens_centred_and_fitted(self):
        host = self.make((1366, 768))
        host.fit_window()
        host.window.set_default_size.assert_called_once_with(880, 668)
        host.window.set_position.assert_called_once_with(host.Gtk.WindowPosition.CENTER)

    def test_unknown_screen_keeps_the_usual_size(self):
        host = self.make(broken=True)
        with patch.object(app, "log"):
            host.fit_window()
        host.window.set_default_size.assert_called_once_with(880, 760)
        host.window.set_position.assert_called_once()


if __name__ == "__main__":
    unittest.main()
