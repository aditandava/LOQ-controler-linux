OC_WARNING = ("This runs the NVIDIA GPU faster than the factory setting. Too high can freeze the screen or crash "
              "the GPU: hold the power button to restart, and the offsets are gone. They also reset at every "
              "reboot. While overclocked the GPU stays awake, so the battery drains faster. The laptop's power "
              "and temperature limits still apply.")


class OverclockMixin:
    """Graphics tab: NVIDIA clock offsets. Read on request, applied after a warning."""

    def build_overclock(self, page):
        card = self.card(page, "NVIDIA offset to overclock")
        self.oc_info, self.oc_pick = None, {}
        self.oc_label = self.add(card, self.label("Offsets are read only on request, so the GPU can sleep.", "muted"))
        self.add(card, self.button("Read GPU clocks", self.read_oc))
        self.oc_box = self.vbox(8)
        self.oc_rows = {}
        for axis, title in OC_TITLES.items():
            self.add(self.oc_box, self.label(title))
            self.oc_rows[axis] = Choice(self, lambda v, a=axis: self.pick_oc(a, v))
            self.add(self.oc_box, self.oc_rows[axis].box)
        self.add(self.oc_box, self.button("Apply", self.apply_oc))
        self.add(self.oc_box, self.button("Back to stock", self.reset_oc))
        self.add(self.oc_box, self.label("MHz added to the factory clock curve. Resets at reboot.", "muted"))
        self.add(card, self.oc_box)
        self.visible(self.oc_box, False)

    def oc_view(self):
        info = self.oc_info
        self.oc_label.set_text(oc_summary(info))
        for axis, row in self.oc_rows.items():
            row.update(oc_options(axis, info, self.oc_pick[axis]), self.oc_pick[axis])
        self.visible(self.oc_box, True)

    def read_oc(self):
        def done(info, error):
            self.set_busy(False)
            if error:
                self.oc_label.set_text(error)
                self.say(error, True)
                return
            self.oc_info = info
            self.oc_pick = {axis: info[axis]["offset"] for axis in OC_TITLES}
            self.oc_view()

        if self.busy:
            return
        if nvidia_state() == "off":
            self.oc_label.set_text("The NVIDIA GPU is switched off.")
            return
        self.set_busy(True)
        self.background(read_overclock, done)

    def pick_oc(self, axis, value):
        if self.oc_info:
            self.oc_pick[axis] = value
            self.oc_view()

    def apply_oc(self):
        if self.busy or not self.oc_info:
            return
        gpc, mem = self.oc_pick["gpc"], self.oc_pick["mem"]
        if (gpc, mem) == (self.oc_info["gpc"]["offset"], self.oc_info["mem"]["offset"]):
            self.say("Those offsets are already set")
            return
        if (gpc > 0 or mem > 0) and not self.confirm(f"Overclock the GPU by {gpc:+d} / {mem:+d} MHz?", OC_WARNING):
            return
        self.act(lambda: set_overclock(gpc, mem), "Applying GPU clock offsets…", lambda _error: self.read_oc())

    def reset_oc(self):
        if self.busy or not self.oc_info:
            return
        self.oc_pick = {"gpc": 0, "mem": 0}
        self.act(lambda: set_overclock(0, 0), "Putting GPU clocks back to stock…", lambda _error: self.read_oc())
