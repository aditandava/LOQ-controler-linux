class DashboardBuildMixin:
    METER_KINDS = {"cpu_temp": "temp", "cpu_use": "load", "memory": "memory",
                   "igpu": "igpu", "dgpu": "dgpu", "vram": "vram",
                   "battery": "battery", "watts": "power"}  # card -> animated picture

    def build_dashboard(self):
        page = self.page("dashboard", "Dashboard")
        grid = self.Gtk.Grid()
        grid.set_column_homogeneous(True)
        grid.set_column_spacing(8)
        grid.set_row_spacing(8)
        page.pack_start(grid, False, False, 0)
        self.dash_grid = grid
        self.dash_gpu_mode = None
        self.dash_cards = {}
        self.stats = {}
        for key, title in (
            ("cpu_temp", "CPU temperature"), ("cpu_use", "CPU load"), ("memory", "Memory"),
            ("igpu", "iGPU load"), ("dgpu", "dGPU load"), ("vram", "VRAM"),
            ("battery", "Battery"), ("watts", "Battery power"), ("fans", "Fans"),
        ):
            box = self.vbox(3)
            box.get_style_context().add_class("card")
            box.get_style_context().add_class(f"k-{key}")  # its own colour and shape
            if key == "fans":
                self.add(box, self.label(title, "muted"))
                self.build_fan_card(box)
                self.dash_cards[key] = box
            else:
                self.build_meter_card(box, key, title)
                self.dash_cards[key] = self.clickable_card(key, box)
        self.apply_gpu_layout(gpu_inventory()["mode"])
        card = self.card(page, "One-click presets")
        row = self.Gtk.Box(spacing=6)
        row.set_homogeneous(False)
        self.preset_buttons = {}
        for key, preset in PRESETS.items():
            button = self.button(preset[0], lambda k=key: self.act(lambda: apply_preset(k)))
            row.pack_start(button, True, True, 0)
            self.preset_buttons[key] = button
        self.add(card, row)
