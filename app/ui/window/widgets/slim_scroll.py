# ------------------------------------------------------------ slim animated scrollbar
# Replaces the classic scrollbar on every tab. The page scrolls as before (wheel, touchpad,
# keys, Tab focus); this draws a thin thumb on the right that fades in while you scroll,
# grows under the pointer, can be dragged, and glides when you click the track.

SCROLL_STRIP = 14        # width of the strip that catches the pointer (px)
SCROLL_REST = 4.0        # thumb width at rest (px)
SCROLL_HOVER = 8.0       # thumb width under the pointer or while dragging (px)
SCROLL_INSET = 3         # gap between the thumb and the window edge (px)
SCROLL_MARGIN = 6        # gap above and below the track (px)
SCROLL_MIN_THUMB = 36    # shortest thumb (px)
SCROLL_IDLE_MS = 900     # how long it stays visible after the last scroll
SCROLL_FADE_SECONDS = 0.22
SCROLL_GROW_SECONDS = 0.16
SCROLL_GLIDE_SECONDS = 0.28


def scroll_ease(t):
    """Fast start, soft landing (0 to 1)."""
    return 1 - (1 - max(0.0, min(1.0, t))) ** 3


def scroll_approach(value, goal, amount):
    """Moves value towards goal by at most amount."""
    if value < goal:
        return min(goal, value + amount)
    return max(goal, value - amount)


def thumb_geometry(height, value, lower, upper, page):
    """(top, length) of the thumb in pixels, or None when the page fits and nothing scrolls."""
    span = upper - lower
    track = height - 2 * SCROLL_MARGIN
    if page <= 0 or span <= page + 0.5 or track <= SCROLL_MIN_THUMB:
        return None
    length = min(track, max(SCROLL_MIN_THUMB, track * page / span))
    fraction = (value - lower) / (span - page)
    return SCROLL_MARGIN + (track - length) * max(0.0, min(1.0, fraction)), length


def value_for_thumb(top, height, lower, upper, page):
    """The scroll position that puts the thumb's top edge at `top`. Inverse of thumb_geometry."""
    geometry = thumb_geometry(height, lower, lower, upper, page)
    if geometry is None:
        return lower
    length = geometry[1]
    room = height - 2 * SCROLL_MARGIN - length
    fraction = 0.0 if room <= 0 else (top - SCROLL_MARGIN) / room
    return lower + max(0.0, min(1.0, fraction)) * (upper - lower - page)


def scroll_pill(cr, x, y, width, length):
    radius = width / 2
    cr.new_sub_path()
    cr.arc(x + radius, y + radius, radius, math.pi, 2 * math.pi)
    cr.arc(x + radius, y + length - radius, radius, 0, math.pi)
    cr.close_path()


class SlimScroll:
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

    # ---- state
    def geometry(self):
        return thumb_geometry(self.area.get_allocated_height(), self.adj.get_value(),
                              self.adj.get_lower(), self.adj.get_upper(), self.adj.get_page_size())

    def animated(self):
        settings = self.ui.Gtk.Settings.get_default()
        return settings is None or bool(settings.get_property("gtk-enable-animations"))

    def wake(self):
        """Shows the thumb and keeps it there until the page has been still for a moment."""
        self.awake = True
        if self.idle_timer is not None:
            self.ui.GLib.source_remove(self.idle_timer)
        self.idle_timer = self.ui.GLib.timeout_add(SCROLL_IDLE_MS, self.on_idle)
        self.run()

    def on_idle(self):
        self.idle_timer, self.awake = None, False
        self.run()
        return False

    # ---- animation
    def run(self):
        """Makes the animation catch up with the goal: at once, or on the next frames."""
        if not self.animated():
            self.opacity = 1.0 if self.visible_goal() else 0.0
            self.grow = 1.0 if self.big_goal() else 0.0
            if self.glide:
                self.adj.set_value(self.glide[1])
                self.glide = None
            self.area.queue_draw()
        elif self.tick_id is None:
            self.last = 0
            self.tick_id = self.area.add_tick_callback(self.on_frame)

    def visible_goal(self):
        return self.awake or self.hover or self.dragging

    def big_goal(self):
        return self.hover or self.dragging

    def step(self, dt):
        """Moves everything on by dt seconds. True while something is still moving."""
        self.opacity = scroll_approach(self.opacity, 1.0 if self.visible_goal() else 0.0,
                                       dt / SCROLL_FADE_SECONDS)
        self.grow = scroll_approach(self.grow, 1.0 if self.big_goal() else 0.0,
                                    dt / SCROLL_GROW_SECONDS)
        moving = False
        if self.glide:
            start, end, progress = self.glide
            progress = min(1.0, progress + dt / SCROLL_GLIDE_SECONDS)
            self.glide = (start, end, progress) if progress < 1.0 else None
            self.adj.set_value(start + (end - start) * scroll_ease(progress))
            moving = progress < 1.0
        self.area.queue_draw()
        goal_opacity = 1.0 if self.visible_goal() else 0.0
        goal_grow = 1.0 if self.big_goal() else 0.0
        return moving or self.opacity != goal_opacity or self.grow != goal_grow

    def on_frame(self, _area, clock):
        now = clock.get_frame_time()  # microseconds
        dt = min(0.05, (now - self.last) / 1e6) if self.last else 1 / 60
        self.last = now
        if self.step(dt):
            return True
        self.tick_id = None
        return False

    # ---- following the page
    def on_value(self, _adj):
        self.wake()

    def needs_bar(self):
        """True while the page is taller than the window. Asks the adjustment, not the strip,
        because a hidden strip has no size to ask."""
        page = self.adj.get_page_size()
        return page > 0 and self.adj.get_upper() - self.adj.get_lower() > page + 0.5

    def on_range(self, _adj):
        self.area.queue_draw()
        if not self.range_pending:
            self.range_pending = True
            self.ui.GLib.idle_add(self.sync_strip)  # not while the window is being laid out

    def sync_strip(self):
        self.range_pending = False
        show = self.needs_bar()
        if self.area.get_visible() != show:
            self.area.set_visible(show)
        return False

    # ---- pointer
    def on_enter(self, _area, _event):
        self.hover = True
        self.wake()
        return False

    def on_leave(self, _area, _event):
        self.hover = False
        self.wake()  # lingers a moment, then fades
        return False

    def on_press(self, _area, event):
        if event.button != 1:
            return False
        geometry = self.geometry()
        if geometry is None:
            return False
        top, length = geometry
        if top <= event.y <= top + length:
            self.dragging, self.grab = True, event.y - top
            self.glide = None
        else:  # a click on the track: glide there, putting the thumb under the pointer
            self.glide_to(self.target_for(event.y - length / 2))
        self.wake()
        return True

    def on_release(self, _area, _event):
        self.dragging = False
        self.wake()
        return True

    def on_motion(self, _area, event):
        if self.dragging and self.geometry() is not None:
            self.adj.set_value(self.target_for(event.y - self.grab))
        return False

    def on_scroll(self, _area, event):
        """The mouse wheel over the strip scrolls the page like it does everywhere else."""
        direction = self.ui.Gdk.ScrollDirection
        if event.direction == direction.UP:
            amount = -1.0
        elif event.direction == direction.DOWN:
            amount = 1.0
        elif event.direction == direction.SMOOTH:
            amount = event.delta_y
        else:
            return False
        step = max(1.0, self.adj.get_page_size()) ** (2 / 3)  # the same distance GTK uses
        self.glide = None
        self.adj.set_value(self.adj.get_value() + amount * step)  # the adjustment clamps it
        return True

    def target_for(self, top):
        return value_for_thumb(top, self.area.get_allocated_height(), self.adj.get_lower(),
                               self.adj.get_upper(), self.adj.get_page_size())

    def glide_to(self, value):
        value = max(self.adj.get_lower(), min(value, self.adj.get_upper() - self.adj.get_page_size()))
        if self.animated():
            self.glide = (self.adj.get_value(), value, 0.0)
            self.run()
        else:
            self.adj.set_value(value)

    # ---- drawing
    def colours(self):
        context = self.area.get_style_context()
        found = {}
        for key, fallback in (("fg", (0.80, 0.84, 0.96)), ("accent", (0.54, 0.71, 0.98))):
            ok, rgba = context.lookup_color(f"loq_{key}")
            found[key] = (rgba.red, rgba.green, rgba.blue) if ok else fallback
        return found

    def on_draw(self, area, cr):
        geometry = self.geometry()
        shown = scroll_ease(self.opacity)
        if geometry is None or shown <= 0.01:
            return False
        top, length = geometry
        grow = scroll_ease(self.grow)
        colours = self.colours()
        width = SCROLL_REST + (SCROLL_HOVER - SCROLL_REST) * grow
        x = area.get_allocated_width() - SCROLL_INSET - width
        height = area.get_allocated_height()
        if grow > 0.01:  # a faint track under the pointer
            scroll_pill(cr, x, SCROLL_MARGIN, width, height - 2 * SCROLL_MARGIN)
            cr.set_source_rgba(*colours["fg"], 0.07 * grow * shown)
            cr.fill()
        colour = tuple(a + (b - a) * grow for a, b in zip(colours["fg"], colours["accent"]))
        scroll_pill(cr, x, top, width, length)
        cr.set_source_rgba(*colour, (0.34 + 0.56 * grow) * shown)
        cr.fill()
        return False
