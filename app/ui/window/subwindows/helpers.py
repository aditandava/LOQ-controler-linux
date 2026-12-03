# -------------------------------------------------- Dashboard sub-windows: shared helpers

SUBWINDOW_TITLES = {
    "cpu_temp": "CPU Temperature",
    "cpu_use": "CPU Load",
    "memory": "Memory",
    "igpu": "Integrated GPU",
    "dgpu": "Discrete GPU",
    "vram": "Dedicated VRAM",
    "battery": "Battery",
    "watts": "Battery Power",
}


def subwin_color(key, value=None):
    if key == "cpu_temp":
        return meter_ramp(METER_TEMP_STOPS, temp_level(value)) if value is not None else METER_TEMP_STOPS[0][1]
    if key == "cpu_use":
        return METER_LOAD
    if key == "memory":
        return METER_MEMORY_LIGHT
    if key == "igpu":
        return METER_IGPU_LIGHT
    if key == "dgpu":
        return METER_DGPU_LIGHT
    if key == "vram":
        return METER_VRAM_LIGHT
    if key == "battery":
        return battery_tint(0.8 if value is None else value / 100.0)
    return METER_POWER_LIGHT


def subwin_summary_text(summary, fmt="{:.0f}", unit=""):
    if not summary:
        return "Min —  ·  Avg —  ·  Max —"
    _, lo, avg, hi = summary
    return f"Min {fmt.format(lo)}{unit}  ·  Avg {fmt.format(avg)}{unit}  ·  Max {fmt.format(hi)}{unit}"


def subwin_fill_grid(ui, grid, rows):
    for child in grid.get_children():
        grid.remove(child)
    if not rows:
        grid.attach(ui.label("No data available.", "muted"), 0, 0, 2, 1)
        grid.show_all()
        return
    for line, (label, value) in enumerate(rows):
        name = ui.label(label, "muted")
        name.set_width_chars(20)
        name.set_valign(ui.Gtk.Align.START)
        val = ui.label(value)
        val.set_xalign(1)
        val.set_hexpand(True)
        val.set_selectable(True)
        grid.attach(name, 0, line, 1, 1)
        grid.attach(val, 1, line, 1, 1)
    grid.show_all()


class WrapChoice:
    """Grid-wrapped row of choice buttons (max 3 per row) for narrow sub-windows."""

    def __init__(self, ui, on_pick, columns=3):
        self.ui, self.on_pick, self.columns = ui, on_pick, columns
        self.box = ui.Gtk.Grid()
        self.box.set_column_spacing(8)
        self.box.set_row_spacing(8)
        self.box.set_column_homogeneous(True)
        self.options, self.buttons = None, {}

    def update(self, options, active, tips=None):
        options = list(options)
        if options != self.options:
            for child in self.box.get_children():
                child.destroy()
            self.options, self.buttons = options, {}
            for idx, (value, label) in enumerate(options):
                button = self.ui.Gtk.Button(label=label)
                button.connect("clicked", lambda _w, v=value: self.on_pick(v))
                button.set_sensitive(not self.ui.busy)
                self.box.attach(button, idx % self.columns, idx // self.columns, 1, 1)
                self.buttons[value] = button
                self.ui.actions.append(button)
            self.box.show_all()
        for value, button in self.buttons.items():
            button.set_tooltip_text((tips or {}).get(value))
            self.ui.flag(button, "active", value == active)
