class SystemBuildMixin:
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

    def copy_report(self):
        text = report_text(self.sys_all or self.sys_report)
        self.Gtk.Clipboard.get(self.Gdk.SELECTION_CLIPBOARD).set_text(text, -1)
        self.say("System report copied")
