# ----------------------------------------------------------- slim scrollbar: the widget

class SlimScroll(SlimScrollAnimationMixin, SlimScrollFollowMixin, SlimScrollPointerMixin,
                 SlimScrollDrawingMixin):
    """A scrolled window with the slim scrollbar on top. Put `.overlay` where the page goes."""

    def __init__(self, ui, scroller):
        self.ui, self.scroller = ui, scroller
        Gtk, Gdk = ui.Gtk, ui.Gdk
        # No classic bar: EXTERNAL still scrolls, it only hides the bar.
        scroller.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.EXTERNAL)
        self.adj = scroller.get_vadjustment()
        self.opacity = self.grow = 0.0
        self.awake = self.hover = self.dragging = False
        self.grab = 0.0
        self.glide = None            # (start, end, progress) while a track click is gliding
        self.idle_timer = self.tick_id = None
        self.range_pending = False
        self.last = 0

        self.area = Gtk.DrawingArea()
        self.area.set_size_request(SCROLL_STRIP, -1)
        self.area.set_halign(Gtk.Align.END)
        self.area.set_valign(Gtk.Align.FILL)
        self.area.set_no_show_all(True)  # shown only while the page is taller than the window
        self.area.get_accessible().set_name("Scroll bar")
        mask = Gdk.EventMask
        self.area.add_events(mask.BUTTON_PRESS_MASK | mask.BUTTON_RELEASE_MASK
                             | mask.POINTER_MOTION_MASK | mask.ENTER_NOTIFY_MASK
                             | mask.LEAVE_NOTIFY_MASK | mask.SCROLL_MASK
                             | mask.SMOOTH_SCROLL_MASK)
        self.area.connect("draw", self.on_draw)
        self.area.connect("button-press-event", self.on_press)
        self.area.connect("button-release-event", self.on_release)
        self.area.connect("motion-notify-event", self.on_motion)
        self.area.connect("enter-notify-event", self.on_enter)
        self.area.connect("leave-notify-event", self.on_leave)
        self.area.connect("scroll-event", self.on_scroll)
        self.adj.connect("value-changed", self.on_value)
        self.adj.connect("changed", self.on_range)

        self.overlay = Gtk.Overlay()
        self.overlay.add(scroller)
        self.overlay.add_overlay(self.area)

    def geometry(self):
        return thumb_geometry(self.area.get_allocated_height(), self.adj.get_value(),
                              self.adj.get_lower(), self.adj.get_upper(), self.adj.get_page_size())


