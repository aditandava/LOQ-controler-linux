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
