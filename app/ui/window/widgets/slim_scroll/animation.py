# ------------------------------------------------------------ slim scrollbar: animation

class SlimScrollAnimationMixin:
    """Fading, growing and gliding."""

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


