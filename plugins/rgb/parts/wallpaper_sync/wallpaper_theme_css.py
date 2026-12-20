GENERATED_MARK = "/* loq-center: made from the wallpaper */"


def wallpaper_theme_text(palette):
    """theme.css with the same names HyDE's template writes, so the app and the plugin read it unchanged."""
    lines = [GENERATED_MARK]
    for name in ("loq_bg", "loq_surface", "loq_border", "loq_fg", "loq_muted",
                 "loq_accent", "loq_accent2", "loq_on_accent"):
        lines.append(f"@define-color {name} {palette[name]};")
    for number, (bright, deep) in enumerate(palette["zones"], 1):
        lines.append(f"@define-color loq_rgb{number} {bright};")
    for number, (bright, deep) in enumerate(palette["zones"], 1):
        lines.append(f"@define-color loq_rgb{number}_alt {deep};")
    return "\n".join(lines) + "\n"


def write_wallpaper_theme(palette):
    """Writes theme.css in one step (a rename), so the window never reads half a file."""
    THEME_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = THEME_FILE.with_name(THEME_FILE.name + ".tmp")
    tmp.write_text(wallpaper_theme_text(palette))
    os.replace(tmp, THEME_FILE)
