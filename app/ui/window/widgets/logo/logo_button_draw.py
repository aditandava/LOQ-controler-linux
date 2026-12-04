class LogoDrawMixin:
    def __init__(self, ui, size=26):
        self.ui = ui
        self.size = size
        self.hover = False
        Gdk = ui.Gdk
        self.area = ui.Gtk.DrawingArea()
        self.area.set_size_request(size, size)
        self.area.set_valign(ui.Gtk.Align.CENTER)
        self.area.set_tooltip_text(f"v{VERSION}")
        # The press must be asked for too: without it GTK sends the press to a parent and the
        # release never reaches this widget.
        self.area.add_events(Gdk.EventMask.ENTER_NOTIFY_MASK | Gdk.EventMask.LEAVE_NOTIFY_MASK
                             | Gdk.EventMask.BUTTON_PRESS_MASK | Gdk.EventMask.BUTTON_RELEASE_MASK)
        self.area.connect("draw", self.on_draw)
        self.area.connect("realize", self.on_realize)
        self.area.connect("enter-notify-event", lambda *_: self.set_hover(True))
        self.area.connect("leave-notify-event", lambda *_: self.set_hover(False))
        self.area.connect("button-release-event", self.on_release)

    def on_draw(self, _area, cr):
        draw_logo(cr, self.size, 1.0 if self.hover else 0.88)
        return False

    def on_realize(self, area):
        display = self.ui.Gdk.Display.get_default()
        cursor = self.ui.Gdk.Cursor.new_from_name(display, "pointer")
        if cursor is not None:
            area.get_window().set_cursor(cursor)
