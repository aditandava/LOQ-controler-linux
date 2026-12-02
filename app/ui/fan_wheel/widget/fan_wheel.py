class FanWheel:
    """A fan on the Dashboard. It spins faster and changes colour as the real fan speeds up."""

    def __init__(self, ui, size=160, mirror=False):
        self.ui = ui
        self.mirror = mirror
        self.area = ui.Gtk.DrawingArea()
        self.shortest = size  # the smallest width and height
        self.height = size
        self.area.set_size_request(size, size)
        self.area.connect("size-allocate", self.on_resize)
        self.area.connect("draw", self.on_draw)
        self.angle = 0.0   # blades
        self.streak = 0.0  # motion blur
        self.flow = 0.0    # airflow streaks, 0 to 1 round and round
        self.waited = 0.0  # seconds towards the next picture; keeps the rhythm even
        self.since = 0.0   # seconds since the last picture: how far the blades turn
        self.level = 0.0   # 0 to 1, drawn right now; eases towards the target
        self.target = 0.0
        self.rpm = None    # None: no reading
        self.housing, self.housing_key = None, None  # baked casing
        self.rotor, self.rotor_key = None, None      # baked turning layers and top layer
        self.rotor_level = 0.0   # the speed level the baked layers were drawn for
        self.rebuild = None      # layers for a new speed level, being drawn between pictures
        self.rebuild_for = None
        self.rebuild_layers = []
        self.baked_for = 0.0     # seconds the current picture spent drawing layers it had to
        self.cost = 0.0  # seconds one picture takes to draw, smoothed: a slow computer gets fewer pictures

    def on_resize(self, area, allocation):
        """The window gives the width; the height follows it. Only the height is requested,
        so the window can always be made narrow again."""
        height = fan_height(allocation.width, self.shortest)
        if height != self.height:
            self.height = height
            self.ui.GLib.idle_add(self.apply_height)  # not while the window is being laid out

    def apply_height(self):
        self.area.set_size_request(self.shortest, self.height)
        return False  # once

    def set_rpm(self, rpm):
        changed = (rpm is None) != (self.rpm is None)
        self.rpm = rpm
        self.target = fan_level(rpm)
        if changed:
            self.area.queue_draw()

    def step(self, dt):
        """Moves the fan for dt seconds. Speeding up and slowing down is gradual."""
        before = self.level
        self.level += (self.target - self.level) * min(1.0, dt * 2.5)
        if abs(self.level - self.target) < 0.005:
            self.level = self.target
        moving = self.level > 0
        if moving:
            self.waited += dt
            self.since += dt
            # Low on purpose: the blur shows the speed. And slower when drawing is slow, but never
            # under FAN_MIN_FPS: the blades turn by the real time that passed, so they keep
            # their speed and only look a little less smooth.
            wait = max(1.0 / FAN_FPS, min(1.0 / FAN_MIN_FPS, self.cost * 2))
            if self.waited >= wait - 0.004:
                self.turn_for(self.since)
                self.since = 0.0
                self.waited = min(self.waited - wait, wait)  # keeps the rhythm; never saves up a burst
                self.area.queue_draw()
        elif self.level != before:
            self.area.queue_draw()
        return moving

    def turn_for(self, seconds):
        """Turns everything for the time since the last picture. One picture never turns the
        blades more than under half the gap between two blades: so they never seem to stand
        still or to go backwards, even when the computer is too busy to draw often."""
        full = 2 * math.pi
        gap = full / FAN_BLADES
        self.angle = (self.angle + min(spin_rate_for(self.level) * full * seconds, gap * 0.45)) % full
        self.streak = (self.streak + min(streak_rate_for(self.level) * full * seconds, 0.5)) % full
        self.flow = (self.flow + min(flow_rate_for(self.level) * seconds, 0.08)) % 1.0

    def on_draw(self, area, cr):
        started = time.perf_counter()
        self.baked_for = 0.0
        guarded("draw fan", self.paint, area, cr)  # a bug draws nothing; it never raises
        # Only what one picture costs to turn and paint. Drawing layers is a one-off and must not
        # make the computer look slow, or the fan would be drawn less often because of it.
        spent = max(0.0, time.perf_counter() - started - self.baked_for)
        self.cost = spent if self.cost == 0.0 else self.cost * 0.8 + spent * 0.2
        return False

    def paint(self, area, cr):
        width, height = area.get_allocated_width(), area.get_allocated_height()
        try:
            scale = max(1, int(area.get_scale_factor()))
        except (TypeError, ValueError):
            scale = 1
        active = self.rpm is not None
        level = layer_level(self.level)
        # Everything heavy is drawn once and kept; it is drawn again only when it looks different
        housing_key = (width, height, scale, self.mirror)
        if housing_key != self.housing_key:
            began = time.perf_counter()
            self.housing = bake_housing(width, height, scale, self.mirror)
            self.housing_key = housing_key
            self.baked_for += time.perf_counter() - began
        rotor_key = (*housing_key, active)
        if rotor_key != self.rotor_key:
            # the first picture, a new size, or a reading that appeared or went: right now
            began = time.perf_counter()
            self.rebuild = None
            self.rotor_level = layer_level(self.level)
            self.rotor = bake_rotor(width, height, scale, self.rotor_level, active, self.mirror)
            self.rotor_key = rotor_key
            self.baked_for += time.perf_counter() - began
        elif self.rebuild is None and self.layers_stale():
            # The speed changed: new layers are drawn one at a time between pictures while the
            # old ones keep turning. A picture itself never waits for them.
            level = layer_level(self.level)
            self.rebuild = bake_rotor_steps(width, height, scale, level, active, self.mirror)
            self.rebuild_for = (rotor_key, level)
            self.rebuild_layers = []
            self.ui.GLib.idle_add(self.rebuild_step)
        # The speed line follows the real level; the baked layers follow the rounded one
        paint_fan(cr, (self.housing, *self.rotor), width, height, self.angle, self.streak,
                  self.flow, self.level, active, self.mirror)

    def layers_stale(self):
        """True when the baked layers are for a clearly different speed. A reading that wobbles
        round the edge between two levels does not count: that would draw layers all the time."""
        want = layer_level(self.level)
        return want != self.rotor_level and abs(self.level - self.rotor_level) > 0.75 / FAN_LAYER_STEPS

    def rebuild_step(self):
        """Draws one more layer for the new speed; True while there is more to do (GLib idle)."""
        steps = self.rebuild
        if steps is None:
            return False
        key, level = self.rebuild_for
        if key != self.rotor_key:  # the size changed meanwhile: its own layers are newer
            self.rebuild = None
            return False
        try:
            self.rebuild_layers.append(next(steps))
            return True
        except StopIteration:
            self.rotor = tuple(self.rebuild_layers)
        except Exception:  # a drawing bug: keep the old layers and do not try this level again
            pass
        self.rotor_level = level
        self.rebuild = None
        self.area.queue_draw()
        return False
