"""The slim scrollbar under the mouse: hover, drag, click and wheel."""
import unittest
from unittest.mock import MagicMock

from case_scrollbar import ScrollbarCase, app


class SlimScrollbarPointerTests(ScrollbarCase):
    def test_thumb_grows_under_the_pointer_and_stays_while_dragging(self):
        bar, adj, _ui = self.make()
        bar.on_enter(None, None)
        self.settle(bar)
        self.assertEqual((bar.opacity, bar.grow), (1.0, 1.0))
        bar.on_idle()
        self.settle(bar)
        self.assertEqual(bar.opacity, 1.0)  # still hovering: stays
        bar.on_leave(None, None)
        bar.on_idle()
        self.settle(bar)
        self.assertEqual((bar.opacity, bar.grow), (0.0, 0.0))

    def test_drag_moves_the_page_and_release_lets_go(self):
        bar, adj, _ui = self.make()
        top, length = app.thumb_geometry(self.HEIGHT, 0, 0, 1000, 300)
        self.assertTrue(bar.on_press(None, MagicMock(button=1, y=top + 10)))
        self.assertTrue(bar.dragging)
        bar.on_motion(None, MagicMock(y=top + 10 + 100))
        self.assertAlmostEqual(adj.value, app.value_for_thumb(top + 100, self.HEIGHT, 0, 1000, 300))
        bar.on_motion(None, MagicMock(y=9999))  # far past the end
        self.assertEqual(adj.value, 700)
        bar.on_release(None, None)
        self.assertFalse(bar.dragging)
        bar.on_motion(None, MagicMock(y=0))
        self.assertEqual(adj.value, 700)  # no longer following the pointer

    def test_other_mouse_buttons_do_nothing(self):
        bar, adj, _ui = self.make()
        self.assertFalse(bar.on_press(None, MagicMock(button=3, y=20)))
        self.assertFalse(bar.dragging)

    def test_clicking_the_track_glides_there(self):
        bar, adj, _ui = self.make()
        self.assertTrue(bar.on_press(None, MagicMock(button=1, y=380)))  # far below the thumb
        self.assertFalse(bar.dragging)
        self.assertEqual(adj.value, 0)  # not a jump
        self.settle(bar)
        self.assertGreater(adj.value, 600)
        self.assertLessEqual(adj.value, 700)
        self.assertIsNone(bar.glide)

    def test_wheel_over_the_strip_scrolls_the_page(self):
        bar, adj, ui = self.make()
        down = MagicMock(direction=ui.Gdk.ScrollDirection.DOWN)
        up = MagicMock(direction=ui.Gdk.ScrollDirection.UP)
        smooth = MagicMock(direction=ui.Gdk.ScrollDirection.SMOOTH, delta_y=0.5)
        self.assertTrue(bar.on_scroll(None, down))
        first = adj.value
        self.assertGreater(first, 0)
        bar.on_scroll(None, smooth)
        self.assertGreater(adj.value, first)
        bar.on_scroll(None, up)
        bar.on_scroll(None, up)
        bar.on_scroll(None, up)
        self.assertEqual(adj.value, 0)  # clamped at the top
        self.assertFalse(bar.on_scroll(None, MagicMock(direction=ui.Gdk.ScrollDirection.LEFT)))


if __name__ == "__main__":
    unittest.main()
