HUE_BINS = 12


def _hex(h, s, v):
    return "#" + "".join(f"{round(c * 255):02X}" for c in colorsys.hsv_to_rgb(h % 1.0, s, v))


def _dominant_colours(pixels, count=4):
    """The strongest, well-apart colours of the picture as (h, s, v, weight), strongest first.

    Dull and very dark pixels are ignored; a grey picture gives grey colours.
    """
    bins = [[0.0, 0.0, 0.0, 0.0] for _ in range(HUE_BINS)]  # weight, h*weight (as x, y: hue is a circle)
    sat_sum = [0.0] * HUE_BINS
    val_sum = [0.0] * HUE_BINS
    total = 0.0
    for r, g, b in pixels:
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        if s < 0.25 or v < 0.25:
            continue
        weight = s * v
        i = int(h * HUE_BINS) % HUE_BINS
        bins[i][0] += weight
        bins[i][1] += weight * math.cos(h * math.tau)
        bins[i][2] += weight * math.sin(h * math.tau)
        sat_sum[i] += weight * s
        val_sum[i] += weight * v
        total += weight
    if total < 0.02 * max(len(pixels), 1):  # nearly grey: one grey for every zone
        grey = sum(max(p) for p in pixels) / (255 * max(len(pixels), 1)) if pixels else 0.5
        return [(0.0, 0.0, min(max(grey, 0.35), 0.9), 1.0)] * count
    order = sorted(range(HUE_BINS), key=lambda i: bins[i][0], reverse=True)
    chosen = []
    for i in order:
        if bins[i][0] <= 0.05 * total and chosen:
            break
        if all(min((i - j) % HUE_BINS, (j - i) % HUE_BINS) >= 1 for j in chosen):
            chosen.append(i)
        if len(chosen) == count:
            break
    colours = []
    for i in chosen:
        weight = bins[i][0]
        hue = math.atan2(bins[i][2], bins[i][1]) / math.tau
        colours.append((hue % 1.0, sat_sum[i] / weight, val_sum[i] / weight, weight))
    while len(colours) < count:  # a picture of one or two colours: repeat the strongest in turn
        colours.append(colours[len(colours) % max(len(chosen), 1)])
    return colours


def wallpaper_palette(pixels):
    """Everything theme.css needs, from the pixels of a wallpaper, or None when there are none."""
    if not pixels:
        return None
    colours = _dominant_colours(pixels)
    main = colours[0]
    zones = []
    for h, s, v, _weight in sorted(colours, key=lambda c: c[0]):  # left to right in hue order
        grey = s < 0.1
        bright = _hex(h, 0 if grey else max(s, 0.55), 0.95 if not grey else max(v, 0.6))
        deep = _hex(h, 0 if grey else max(s, 0.85), 0.55 if not grey else 0.3)
        zones.append((bright, deep))
    h, s, _v, _w = main
    s = 0.0 if s < 0.1 else min(s, 0.45)
    second = colours[1]
    return {
        "loq_bg": _hex(h, s, 0.12), "loq_surface": _hex(h, s, 0.20), "loq_border": _hex(h, s * 0.8, 0.32),
        "loq_fg": _hex(h, s * 0.15, 0.96), "loq_muted": _hex(h, s * 0.35, 0.75),
        "loq_accent": _hex(main[0], 0 if main[1] < 0.1 else max(main[1], 0.5), 0.95),
        "loq_accent2": _hex(second[0], 0 if second[1] < 0.1 else max(second[1], 0.45), 0.92),
        "loq_on_accent": _hex(h, s, 0.12),
        "zones": zones,
    }
