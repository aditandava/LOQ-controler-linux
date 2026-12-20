# ------------------------------------------------------- Off / Light / Dark: the widget

class ModeSwitch(ModeSwitchAnimationMixin, ModeSwitchColoursMixin, ModeSwitchInputMixin):
    """Off / Light / Dark: one control with a pill that slides to the picked mode.

    The pill shows the HyDE colours of that mode. Click a segment, or use the arrow keys.
    """

    def __init__(self, ui, mode, on_pick):
        self.ui, self.on_pick = ui, on_pick
        self.index = self._index_of(mode)
        self.edges = self.start = (self.index, self.index + 1)
        self.progress = 1.0
        self.hover = None
        self.timer = None
        self.last = 0
        self.stamp = file_stamp(THEME_FILE)  # which theme.css the colours below came from
        self.shades = hyde_shades()
        self.fade, self.fade_from = 1.0, None  # easing from the old theme colours to the new
        self.area = ui.Gtk.DrawingArea()
        self.area.set_size_request(320, 44)
        self.area.set_can_focus(True)
        self.area.get_accessible().set_name("Wallpaper sync mode")
        mask = ui.Gdk.EventMask
        self.area.add_events(mask.BUTTON_PRESS_MASK | mask.POINTER_MOTION_MASK
                             | mask.LEAVE_NOTIFY_MASK
                             | mask.KEY_PRESS_MASK | mask.FOCUS_CHANGE_MASK)
        self.area.connect("draw", self.on_draw)
        self.area.connect("button-press-event", self.on_click)
        self.area.connect("motion-notify-event", self.on_motion)
        self.area.connect("leave-notify-event", self.on_leave)
        self.area.connect("key-press-event", self.on_key)
        self.area.connect("focus-in-event", self.on_focus)
        self.area.connect("focus-out-event", self.on_focus)
        self.area.connect("style-updated", self.on_style)

    @staticmethod
    def _index_of(mode):
        return [value for value, _label in HYDE_MODE_OPTS].index(mode)

    @property
    def mode(self):
        return HYDE_MODE_OPTS[self.index][0]

    def on_draw(self, area, cr):
        theme = self._theme(area)
        font = area.get_pango_context().get_font_description()
        draw_mode_switch(cr, area.get_allocated_width(), area.get_allocated_height(),
                         self.edges, self._palettes(theme), theme,
                         family=font.get_family() or "sans-serif",
                         hover=self.hover if area.get_sensitive() else None,
                         focus=area.has_focus())
        return False


