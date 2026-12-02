"""Shared set-up for the slim scrollbar tests."""
import unittest
from unittest.mock import MagicMock

from helpers import load

app = load("src/loq-center", "loq_center_app_scroll")


class FakeAdjustment:
    """Just enough of Gtk.Adjustment: a clamped value and the numbers around it."""

    def __init__(self, upper=1000.0, page=300.0, value=0.0):
        self.lower, self.upper, self.page, self.value = 0.0, upper, page, value
        self.handlers = {}

    def connect(self, name, handler):
        self.handlers[name] = handler

    def get_value(self):
        return self.value

    def set_value(self, value):
        self.value = max(self.lower, min(value, self.upper - self.page))
        if "value-changed" in self.handlers:
            self.handlers["value-changed"](self)

    get_lower = lambda self: self.lower
    get_upper = lambda self: self.upper
    get_page_size = lambda self: self.page


class ScrollbarCase(unittest.TestCase):
    """Makes a bar over a pretend page; it has no tests of its own."""

    HEIGHT = 400  # the strip is as tall as the window

    def make(self, **numbers):
        ui = MagicMock()
        adj = FakeAdjustment(**numbers)
        scroller = MagicMock()
        scroller.get_vadjustment.return_value = adj
        bar = app.SlimScroll(ui, scroller)
        bar.area.get_allocated_height.return_value = self.HEIGHT
        bar.area.get_allocated_width.return_value = app.SCROLL_STRIP
        return bar, adj, ui

    def settle(self, bar, seconds=2.0):
        for _frame in range(int(seconds * 60)):
            if not bar.step(1 / 60):
                break
