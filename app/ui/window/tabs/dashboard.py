class DashboardMixin:
    """Dashboard tab (stats, fans, presets)."""

    METER_KINDS = {"cpu_temp": "temp", "cpu_use": "load", "memory": "memory",
                   "battery": "battery", "watts": "power"}  # card -> animated picture

    def build_dashboard(self):
        page = self.page("dashboard", "Dashboard")
        grid = self.Gtk.Grid()
        grid.set_column_homogeneous(True)
        grid.set_column_spacing(10)
        grid.set_row_spacing(10)
        page.pack_start(grid, False, False, 0)
        self.stats = {}
        items = [("cpu_temp", "CPU temperature"), ("cpu_use", "CPU load"), ("memory", "Memory"),
                 ("battery", "Battery"), ("watts", "Battery power"), ("fans", "Fans")]
        # column, row, width: the fans get a whole row to themselves
        spots = {"watts": (1, 1, 2), "fans": (0, 2, 3)}
        for index, (key, title) in enumerate(items):
            box = self.vbox(6)
            box.get_style_context().add_class("card")
            column, line, width = spots.get(key, (index % 3, index // 3, 1))
            grid.attach(box, column, line, width, 1)
            if key == "fans":
                self.add(box, self.label(title, "muted"))
                self.build_fan_card(box)
            else:
                self.build_meter_card(box, key, title)
        card = self.card(page, "One-click presets")
        row = self.Gtk.Box(spacing=8)
        row.set_homogeneous(True)
        self.preset_buttons = {}
        for key, preset in PRESETS.items():
            button = self.button(preset[0], lambda k=key: self.act(lambda: apply_preset(k)))
            row.pack_start(button, True, True, 0)
            self.preset_buttons[key] = button
        self.add(card, row)

    def build_meter_card(self, box, key, title):
        """A card with its title and status pill on top, the animated picture and the number."""
        Align = self.Gtk.Align
        head = self.Gtk.Box(spacing=8)
        head.pack_start(self.label(title, "muted"), True, True, 0)
        pill = self.label("…", "pill")
        pill.set_line_wrap(False)
        pill.set_valign(Align.CENTER)
        head.pack_end(pill, False, False, 0)
        self.add(box, head)
        art = MeterArt(self, self.METER_KINDS[key])
        self.meter_arts.append(art)
        value = self.label("…", "value")
        value.set_line_wrap(False)
        if key in ("cpu_temp", "cpu_use", "memory"):
            value.get_style_context().add_class("gauge")
        if key == "watts":  # the big number sits above the waves, which fill the card's width
            self.add(box, value)
            art.area.set_hexpand(True)
            self.add(box, art.area)
        else:  # the number sits in the picture: in the middle, or above the battery
            overlay = self.Gtk.Overlay()
            overlay.add(art.area)
            value.set_halign(Align.CENTER)
            value.set_valign(Align.START if key == "battery" else Align.CENTER)
            value.set_margin_top(4)
            overlay.add_overlay(value)
            overlay.set_overlay_pass_through(value, True)
            self.add(box, overlay)
        self.stats[key] = (value, art, pill)


