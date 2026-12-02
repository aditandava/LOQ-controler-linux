def is_grey(hex_color):
    r, g, b = hex_to_rgb(hex_color)
    return max(r, g, b) - min(r, g, b) <= 0.08 * max(r, g, b)


def pick_tone(shades, tone):
    """From HyDE's shades of one colour: the brightest for "light", a rich dark one for "dark"."""
    ordered = sorted(shades, key=luminance)
    if tone != "dark":
        return ordered[-1]
    if not is_grey(ordered[0]):
        return deepen(ordered[0])
    # A grey theme has no hue to enrich: use its dark shade, or dim the only one.
    return ordered[0] if ordered[0] != ordered[-1] else darker(ordered[0])


