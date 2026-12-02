REPO_URL = "https://github.com/aditandava/LOQ-controler-linux"

# The three sections of the O in icon/loq-center.svg, drawn without its rounded background:
# (start angle, end angle in degrees, gradient start colour, gradient end colour).
LOGO_ARCS = (
    (-82.5, 22.5, (0xd9, 0xb8, 0xf7), (0xc7, 0x9b, 0xf0)),
    (37.5, 142.5, (0xf3, 0xcf, 0xcb), (0xeb, 0xbc, 0xba)),
    (157.5, 262.5, (0xa4, 0x7b, 0xe0), (0x7f, 0x5c, 0xc4)),
)
LOGO_CORE = (0xc7, 0x9b, 0xf0)
LOGO_RING = (0x1e, 0x1e, 0x2e)


def logo_rgb(colour):
    return tuple(part / 255 for part in colour)


def draw_logo(cr, size, alpha=1.0):
    """Paints the LOQ mark into a square of `size` pixels, on a see-through background.

    The drawing uses the 512 x 512 grid of icon/loq-center.svg. Without the background tile
    the mark only fills the middle 384 x 384, so that part is scaled up to fill the square."""
    import cairo
    cr.save()
    cr.scale(size / 384, size / 384)
    cr.translate(-64, -64)
    cr.push_group()
    cr.set_line_width(62)
    cr.set_line_cap(cairo.LINE_CAP_BUTT)
    for start, end, light, dark in LOGO_ARCS:
        a, b = math.radians(start), math.radians(end)
        xs = [256 + 150 * math.cos(a + (b - a) * i / 24) for i in range(25)]
        ys = [256 + 150 * math.sin(a + (b - a) * i / 24) for i in range(25)]
        paint = cairo.LinearGradient(min(xs), min(ys), max(xs), max(ys))
        paint.add_color_stop_rgb(0, *logo_rgb(light))
        paint.add_color_stop_rgb(1, *logo_rgb(dark))
        cr.set_source(paint)
        cr.new_path()
        cr.arc(256, 256, 150, a, b)
        cr.stroke()
    glow = cairo.RadialGradient(256, 256, 0, 256, 256, 86)
    glow.add_color_stop_rgba(0, *logo_rgb(LOGO_CORE), 0.55)
    glow.add_color_stop_rgba(1, *logo_rgb(LOGO_CORE), 0.0)
    cr.set_source(glow)
    cr.new_path()
    cr.arc(256, 256, 86, 0, 2 * math.pi)
    cr.fill()
    cr.set_source_rgb(*logo_rgb(LOGO_CORE))
    cr.new_path()
    cr.arc(256, 256, 30, 0, 2 * math.pi)
    cr.fill()
    cr.set_source_rgba(*logo_rgb(LOGO_RING), 0.35)
    cr.set_line_width(6)
    cr.new_path()
    cr.arc(256, 256, 30, 0, 2 * math.pi)
    cr.stroke()
    cr.pop_group_to_source()
    cr.paint_with_alpha(alpha)
    cr.restore()


class LogoButton:
    """The LOQ mark beside the window title. The tooltip gives the version and a click opens
    the project page on GitHub."""

    def __init__(self, ui, size=34):
        self.ui = ui
        self.size = size
        self.hover = False
        Gdk = ui.Gdk
        self.area = ui.Gtk.DrawingArea()
        self.area.set_size_request(size, size)
        self.area.set_valign(ui.Gtk.Align.CENTER)
        self.area.set_tooltip_text(f"LOQ Center v{VERSION}\nClick to open the GitHub page")
        self.area.add_events(Gdk.EventMask.ENTER_NOTIFY_MASK | Gdk.EventMask.LEAVE_NOTIFY_MASK
                             | Gdk.EventMask.BUTTON_RELEASE_MASK)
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

    def set_hover(self, on):
        self.hover = on
        self.area.queue_draw()
        return False

    def on_release(self, _area, event):
        if event.button == 1:
            self.open_page()
        return True

    def open_page(self):
        ui = self.ui
        try:
            opened = ui.Gtk.show_uri_on_window(ui.window, REPO_URL, ui.Gdk.CURRENT_TIME)
        except ui.GLib.Error:
            opened = False
        if not opened:
            try:
                subprocess.Popen(["xdg-open", REPO_URL], stdout=subprocess.DEVNULL,
                                 stderr=subprocess.DEVNULL, start_new_session=True)
            except OSError:
                ui.status.set_text(f"Could not open a browser. The page is {REPO_URL}")
