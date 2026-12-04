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
