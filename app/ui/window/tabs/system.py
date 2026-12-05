class SystemMixin:
    """System tab: what this computer is made of (read from the system, not typed in)."""

    def build_system(self):
        page = self.page("system", "System")
        card = self.card(page, "System information")
        self.add(card, self.label("Everything here is read from this computer. The brand of the memory "
                                  "chips needs your password. NVIDIA memory is read on request, so the "
                                  "GPU can sleep.", "muted"))
        row = self.Gtk.Box(spacing=8)
        for text, callback in (("Refresh", self.refresh_system),
                               ("Read memory modules", self.read_memory_modules),
                               ("Read NVIDIA memory", self.read_nvidia_memory),
                               ("Copy report", self.copy_report)):
            row.pack_start(self.button(text, callback), False, False, 0)
        self.add(card, row)
        self.sys_box = self.vbox(12)
        page.pack_start(self.sys_box, False, False, 0)
        self.refresh_system()

    def refresh_system(self):
        def done(result, error):
            if error:
                self.say(error, True)
            else:
                self.sys_report = result
                self.render_system()

        self.background(system_report, done)

    def render_system(self):
        """Draws one card per section. Rows read on request (memory modules, NVIDIA) are added."""
        for child in self.sys_box.get_children():
            self.sys_box.remove(child)
        sections = [(title, list(rows)) for title, rows in self.sys_report]
        for title, rows in self.sys_extra.values():
            target = next((s for s in sections if s[0] == title), None)
            if target:
                target[1].extend(rows)
            else:
                sections.append((title, list(rows)))
        self.sys_all = sections
        for title, rows in sections:
            card = self.card(self.sys_box, title)
            grid = self.Gtk.Grid()
            grid.set_column_spacing(16)
            grid.set_row_spacing(4)
            for line, (label, value) in enumerate(rows):
                name = self.label(label.strip(), "muted")
                name.set_width_chars(22)
                name.set_valign(self.Gtk.Align.START)
                if label.startswith("  "):  # a detail of the row above
                    name.set_margin_start(14)
                text = self.label(value)
                text.set_selectable(True)
                text.set_hexpand(True)
                grid.attach(name, 0, line, 1, 1)
                grid.attach(text, 1, line, 1, 1)
            self.add(card, grid)
        self.sys_box.show_all()

    def read_memory_modules(self):
        def done(result, error):
            self.set_busy(False)
            if error:
                self.say(error, True)
                return
            self.sys_extra["modules"] = ("Memory", result)
            self.render_system()
            if getattr(self, "last_data", None) is not None and hasattr(self, "update_subwindows"):
                self.update_subwindows(self.last_data)
            self.say("Memory modules read")

        if self.busy:
            return
        self.set_busy(True)
        self.background(memory_modules, done)

    def read_nvidia_memory(self):
        def done(result, error):
            self.set_busy(False)
            if error:
                self.say(error, True)
                return
            self.sys_extra["nvidia"] = ("Graphics", result)
            self.render_system()
            self.say("NVIDIA memory read")

        if self.busy:
            return
        if nvidia_state() == "off":
            self.say("The NVIDIA GPU is switched off")
            return
        self.set_busy(True)
        self.background(nvidia_memory, done)

    def copy_report(self):
        text = report_text(self.sys_all or self.sys_report)
        self.Gtk.Clipboard.get(self.Gdk.SELECTION_CLIPBOARD).set_text(text, -1)
        self.say("System report copied")


