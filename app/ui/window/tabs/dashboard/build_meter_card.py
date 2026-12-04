class DashboardCardMixin:
    def build_meter_card(self, box, key, title):
        """A card with its title and status pill on top, the animated picture and the number."""
        Align = self.Gtk.Align
        head = self.Gtk.Box(spacing=6)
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
        if key in ("cpu_temp", "cpu_use", "memory", "igpu", "dgpu", "vram"):
            value.get_style_context().add_class("gauge")
        if key == "cpu_temp":
            value.get_style_context().add_class("hero")  # the big card gets a bigger number
        self.live_number(key, value)
        if key == "watts":  # the big number sits above the waves, which fill the card's width
            self.add(box, value)
            art.area.set_hexpand(True)
            self.add(box, art.area)
            self.build_live_card(box, key)
        else:  # the number sits in the picture; a wide card puts the graph beside the picture
            overlay = self.Gtk.Overlay()
            overlay.add(art.area)
            value.set_halign(Align.CENTER)
            value.set_valign(Align.START if key == "battery" else Align.CENTER)
            value.set_margin_top(2)
            overlay.add_overlay(value)
            overlay.set_overlay_pass_through(value, True)
            body = self.Gtk.Box(orientation=self.Gtk.Orientation.VERTICAL, spacing=4)
            body.pack_start(overlay, True, True, 0)
            spark = self.build_live_card(box, key, body)
            body.pack_start(spark.area, False, False, 0)
            box.pack_start(body, True, True, 0)
            self.adapt_on_resize(body, overlay, spark)
        self.stats[key] = (value, art, pill)
