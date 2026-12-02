# ------------------------------------------------------------ Off / Light / Dark: input

class ModeSwitchInputMixin:
    """Clicks, arrow keys, hover and focus."""

    def _segment_at(self, x):
        segment = (self.area.get_allocated_width() - 2 * MODE_PAD) / len(HYDE_MODE_OPTS)
        return max(0, min(len(HYDE_MODE_OPTS) - 1, int((x - MODE_PAD) // max(1.0, segment))))

    def _pick(self, index):
        if index != self.index and 0 <= index < len(HYDE_MODE_OPTS):
            self.on_pick(HYDE_MODE_OPTS[index][0])  # the tab saves it, then calls set_mode

    def on_click(self, _area, event):
        if event.button == 1:
            self._pick(self._segment_at(event.x))
        return True

    def on_key(self, _area, event):
        move = {self.ui.Gdk.KEY_Left: -1, self.ui.Gdk.KEY_Right: 1}.get(event.keyval)
        if move is None:
            return False
        self._pick(self.index + move)
        return True

    def on_motion(self, _area, event):
        hover = self._segment_at(event.x)
        if hover != self.hover:
            self.hover = hover
            self.area.queue_draw()
        return False

    def on_leave(self, _area, _event):
        self.hover = None
        self.area.queue_draw()
        return False

    def on_focus(self, _area, _event):
        self.area.queue_draw()
        return False


