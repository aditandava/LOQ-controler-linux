class SubWindowsLayoutMixin:
    SUBWIN_BUILDERS = {
        "cpu_temp": ("build_sub_cpu_temp", "update_sub_cpu_temp"),
        "cpu_use": ("build_sub_cpu_load", "update_sub_cpu_load"),
        "memory": ("build_sub_memory", "update_sub_memory"),
        "igpu": ("build_sub_igpu", "update_sub_igpu"),
        "dgpu": ("build_sub_dgpu", "update_sub_dgpu"),
        "vram": ("build_sub_vram", "update_sub_vram"),
        "battery": ("build_sub_battery", "update_sub_battery"),
        "watts": ("build_sub_power", "update_sub_power"),
    }

    def subwin_hero_card(self, body, key, fixed_range, unit):
        card = self.card(body, SUBWINDOW_TITLES[key])
        top = self.Gtk.Box(spacing=8)
        value = self.label("…", "value")
        pill = self.label("…", "pill")
        pill.set_valign(self.Gtk.Align.CENTER)
        top.pack_start(value, True, True, 0)
        top.pack_end(pill, False, False, 0)
        self.add(card, top)
        summary = self.add(card, self.label("Min —  ·  Avg —  ·  Max —", "muted"))
        spark = SparklineWidget(self, subwin_color(key), fixed_range=fixed_range, unit=unit)
        self.add(card, spark.area)
        return {"value": value, "pill": pill, "summary": summary, "spark": spark}

    def subwin_grid(self, parent):
        grid = self.Gtk.Grid()
        grid.set_column_spacing(12)
        grid.set_row_spacing(6)
        self.add(parent, grid)
        return grid
