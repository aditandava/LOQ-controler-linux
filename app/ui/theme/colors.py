# ------------------------------------------------------------------------ theme

BASE_COLORS = {
    "loq_bg": "#1e1e2e", "loq_surface": "#2a2b3d", "loq_border": "#45475a",
    "loq_fg": "#f5e9e4", "loq_muted": "#b4b7d1", "loq_accent": "#c79bf0", "loq_accent2": "#ebbcba",
    "loq_on_accent": "#1e1e2e",
}


# Files in ~/.config/loq-center that the window follows as they change, and how long the
# writing must have been quiet before they are read again.
THEME_WATCHED = {THEME_FILE.name, "rgb.json"}


THEME_SETTLE_MS = 250  # longer than GLib's ~100 ms gap between file events, so one reload


