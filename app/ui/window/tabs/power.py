class PowerMixin:
    """Power tab (performance mode, charging, sleep timer, lid)."""

    def build_power(self):
        page = self.page("power", "Power")
        card = self.card(page, "Performance mode")
        self.profile_row = Choice(self, lambda v: self.act(lambda: set_profile(v)))
        self.add(card, self.profile_row.box)
        self.profile_note = self.add(card, self.label("", "muted"))
        card = self.card(page, "Battery charging")
        self.charge_row = Choice(self, lambda v: self.act(lambda: set_charge(v)))
        self.add(card, self.charge_row.box)
        self.charge_note = self.add(card, self.label("", "muted"))
        self.idle_card = self.card(page, "Sleep & idle timer (hypridle)")
        self.idle_row = Choice(self, lambda v: self.act(lambda: set_idle(v)))
        self.add(self.idle_card, self.idle_row.box)
        self.idle_note = self.add(self.idle_card, self.label("", "muted"))
        self.lid_card = self.card(page, "Lid and power button")
        self.lid_rows = {}
        for source, where in LID_WHERE.items():
            self.add(self.lid_card, self.label(where, "caption"))
            self.lid_rows[source] = Choice(self, lambda v, s=source: self.ask_lid(s, v))
            self.add(self.lid_card, self.lid_rows[source].box)
        self.lid_note = self.add(self.lid_card, self.label("", "muted"))
        card = self.card(page, "Battery health")
        self.health = self.add(card, self.label("…"))

    def ask_lid(self, source, action):
        """A lid or power-button choice was pressed. Asks first for the choices that can lose work or overheat."""
        shown = ((self.last_data or {}).get("lid") or {})
        if self.busy or shown.get(source) == action:
            return
        if source != "button" and action in LID_WARNINGS:  # the power button already powers off by default
            title, body = LID_WARNINGS[action]
            where = "on battery" if source == "battery" else "while plugged in"
            if not self.confirm(title, body.format(where=where)):
                return
        self.act(lambda: set_lid_action(source, action), "Changing the lid action…")
