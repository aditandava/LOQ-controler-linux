class LogoOpenMixin:
    def open_page(self):
        commands = page_commands()

        def work():
            if not run_page_commands(commands):
                self.ui.GLib.idle_add(self.page_failed)

        threading.Thread(target=work, daemon=True).start()  # a browser can take a while to start

    def page_failed(self):
        """No browser took the page: try GTK's own handler, else copy the address."""
        ui = self.ui
        try:
            if ui.Gtk.show_uri_on_window(ui.window, REPO_URL, ui.Gdk.CURRENT_TIME):
                return False
        except ui.GLib.Error:
            pass
        ui.Gtk.Clipboard.get(ui.Gdk.SELECTION_CLIPBOARD).set_text(REPO_URL, -1)
        ui.status.set_text(f"No browser found. Address copied: {REPO_URL}")
        return False
