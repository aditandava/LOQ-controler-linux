def hyde_shades():
    """The HyDE shades available for each of the four zones, or None."""
    zones = _theme_shades() or _cache_shades()
    if zones:
        return zones
    text = _read(THEME_FILE)
    if text:
        hits = re.findall(r"@define-color\s+loq_accent\S*\s+(#[0-9A-Fa-f]{6})", text)
        if hits:
            return [[c.upper()] for c in (hits * 4)[:4]]
    return None


def hyde_colors(tone="light"):
    """The four keyboard colours in the "light" or "dark" tone, or None."""
    zones = hyde_shades()
    if not zones:
        return None
    return [pick_tone(shades, tone) for shades in zones]


def hyde_profile():
    """What the keyboard shows while HyDE sync is on. Saved profiles play no part."""
    colors = hyde_colors(load_hyde_mode())
    if not colors:
        return None
    return {"colors": colors, "effect": "Static",
            "brightness": load_hyde_brightness(), "speed": 1}


