def _theme_shades():
    """Keyboard colours from theme.css: [main] or [main, alt] for each of the four zones.

    theme.css is written by HyDE in the same run that calls --hyde-sync, so it is never stale.
    """
    text = _read(THEME_FILE)
    if not text:
        return None
    found = {(int(zone), bool(alt)): colour.upper() for zone, alt, colour in re.findall(
        r"@define-color\s+loq_rgb([1-4])(_alt)?\s+(#[0-9A-Fa-f]{6})", text)}
    if not all((zone, False) in found for zone in (1, 2, 3, 4)):
        return None
    return [[found[key] for key in ((zone, False), (zone, True)) if key in found]
            for zone in (1, 2, 3, 4)]


