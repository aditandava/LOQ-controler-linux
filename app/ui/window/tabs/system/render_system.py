class SystemRenderMixin:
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
