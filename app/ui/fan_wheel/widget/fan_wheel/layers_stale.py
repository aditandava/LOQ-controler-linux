class FanWheelCacheMixin:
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
