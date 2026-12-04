class FanWheelPaintMixin:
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
