"""The slim scrollbar: size, visibility and animation."""
import unittest
from unittest.mock import MagicMock

from case_scrollbar import FakeAdjustment, ScrollbarCase, app


class SlimScrollbarTests(ScrollbarCase):
    def test_thumb_fits_the_page_and_follows_it(self):
        self.assertIsNone(app.thumb_geometry(400, 0, 0, 300, 300))   # nothing to scroll
        self.assertIsNone(app.thumb_geometry(400, 0, 0, 300.4, 300))
        top, length = app.thumb_geometry(400, 0, 0, 1000, 300)
        self.assertEqual(top, app.SCROLL_MARGIN)
        self.assertAlmostEqual(length, (400 - 2 * app.SCROLL_MARGIN) * 0.3)
        top, length = app.thumb_geometry(400, 700, 0, 1000, 300)     # scrolled to the end
        self.assertAlmostEqual(top + length, 400 - app.SCROLL_MARGIN)
        _top, length = app.thumb_geometry(400, 0, 0, 100000, 300)    # a very long page
        self.assertEqual(length, app.SCROLL_MIN_THUMB)

    def test_dragging_the_thumb_is_the_inverse_of_drawing_it(self):
        for value in (0, 1, 123.4, 350, 699, 700):
            top, _length = app.thumb_geometry(400, value, 0, 1000, 300)
            self.assertAlmostEqual(app.value_for_thumb(top, 400, 0, 1000, 300), value, places=6)
        self.assertEqual(app.value_for_thumb(-50, 400, 0, 1000, 300), 0)       # clamped
        self.assertEqual(app.value_for_thumb(9999, 400, 0, 1000, 300), 700)
        self.assertEqual(app.value_for_thumb(10, 400, 0, 200, 300), 0)         # fits: no range

    def test_classic_bar_is_hidden_but_the_page_still_scrolls(self):
        ui = MagicMock()
        scroller = MagicMock()
        scroller.get_vadjustment.return_value = FakeAdjustment()
        app.SlimScroll(ui, scroller)
        scroller.set_policy.assert_called_once_with(
            ui.Gtk.PolicyType.NEVER, ui.Gtk.PolicyType.EXTERNAL)

    def test_strip_only_exists_while_the_page_is_taller_than_the_window(self):
        bar, adj, _ui = self.make()
        self.assertTrue(bar.needs_bar())
        bar.area.get_visible.return_value = False
        bar.sync_strip()
        bar.area.set_visible.assert_called_once_with(True)
        adj.upper = adj.page  # the content shrank to fit
        bar.area.set_visible.reset_mock()
        bar.area.get_visible.return_value = True
        bar.sync_strip()
        bar.area.set_visible.assert_called_once_with(False)

    def test_layout_changes_are_handled_after_layout_not_during_it(self):
        bar, adj, ui = self.make()
        adj.handlers["changed"](adj)
        adj.handlers["changed"](adj)  # many in a row: one pass
        self.assertEqual(ui.GLib.idle_add.call_count, 1)
        self.assertFalse(bar.sync_strip())
        adj.handlers["changed"](adj)
        self.assertEqual(ui.GLib.idle_add.call_count, 2)

    def test_thumb_fades_in_while_scrolling_and_out_when_still(self):
        bar, adj, ui = self.make()
        self.assertEqual(bar.opacity, 0.0)
        adj.set_value(50)  # scrolled: wakes up
        self.assertEqual(ui.GLib.timeout_add.call_args[0][0], app.SCROLL_IDLE_MS)
        self.assertEqual(bar.area.add_tick_callback.call_count, 1)
        self.settle(bar)
        self.assertEqual(bar.opacity, 1.0)
        self.assertEqual(bar.grow, 0.0)  # thin until the pointer comes
        adj.set_value(60)
        adj.set_value(70)
        self.assertEqual(bar.area.add_tick_callback.call_count, 1)  # one frame callback, not many
        self.assertEqual(ui.GLib.source_remove.call_count, 2)       # the idle timer was pushed back
        self.assertFalse(bar.on_idle())
        self.settle(bar)
        self.assertEqual(bar.opacity, 0.0)
        self.assertFalse(bar.step(1 / 60))  # finished: the frame callback ends

    def test_no_motion_when_the_desktop_turns_animations_off(self):
        bar, adj, ui = self.make()
        ui.Gtk.Settings.get_default.return_value.get_property.return_value = False
        bar.on_enter(None, None)
        self.assertEqual((bar.opacity, bar.grow), (1.0, 1.0))  # at once
        bar.area.add_tick_callback.assert_not_called()
        bar.on_press(None, MagicMock(button=1, y=380))
        self.assertGreater(adj.value, 600)  # the click went straight there

    def test_every_tab_page_gets_the_slim_bar(self):
        import inspect
        source = inspect.getsource(app.WidgetsMixin.page)
        self.assertIn("SlimScroll(self, scroller)", source)
        self.assertIn("slim.overlay", source)


if __name__ == "__main__":
    unittest.main()
