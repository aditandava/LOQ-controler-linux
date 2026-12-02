# ------------------------------------------------------------- window size and position

WINDOW_SIZE = (880, 760)  # the size the window likes to have
WINDOW_MARGIN = (40, 100)  # room kept free beside and above/below it: the top bar, the dock


def window_size(work_width, work_height):
    """The window size for a screen's usable area: the usual size, or smaller so that it fits."""
    return (max(560, min(WINDOW_SIZE[0], work_width - WINDOW_MARGIN[0])),
            max(480, min(WINDOW_SIZE[1], work_height - WINDOW_MARGIN[1])))


class WindowFitMixin:
    """Fits the window to the screen it opens on."""

    def fit_window(self):
        """Opens in the middle of the screen and never bigger than its usable area, so it cannot
        end up under the top bar. (A Wayland compositor may place the window itself.)"""
        size = WINDOW_SIZE
        try:
            display = self.Gdk.Display.get_default()
            monitor = display.get_primary_monitor() or display.get_monitor(0)
            area = monitor.get_workarea()
            size = window_size(area.width, area.height)
        except Exception:
            log(f"window size: {traceback.format_exc().strip()}")
        self.window.set_default_size(*size)
        self.window.set_position(self.Gtk.WindowPosition.CENTER)


