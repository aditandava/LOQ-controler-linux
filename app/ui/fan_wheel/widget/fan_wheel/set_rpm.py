class FanWheelSpinMixin:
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
