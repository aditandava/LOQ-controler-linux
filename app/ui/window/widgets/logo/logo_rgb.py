def logo_rgb(colour):
    return tuple(part / 255 for part in colour)


def draw_logo(cr, size, alpha=1.0):
    """Paints the LOQ mark into a square of `size` pixels, on a see-through background.

    The drawing uses the 512 x 512 grid of icon/loq-center.svg. Without the background tile
    the mark only fills the middle 384 x 384, so that part is scaled up to fill the square."""
    import cairo
    cr.save()
    cr.scale(size / 384, size / 384)
    cr.translate(-64, -64)
    cr.push_group()
    cr.set_line_width(62)
    cr.set_line_cap(cairo.LINE_CAP_BUTT)
    for start, end, light, dark in LOGO_ARCS:
        a, b = math.radians(start), math.radians(end)
        xs = [256 + 150 * math.cos(a + (b - a) * i / 24) for i in range(25)]
        ys = [256 + 150 * math.sin(a + (b - a) * i / 24) for i in range(25)]
        paint = cairo.LinearGradient(min(xs), min(ys), max(xs), max(ys))
        paint.add_color_stop_rgb(0, *logo_rgb(light))
        paint.add_color_stop_rgb(1, *logo_rgb(dark))
        cr.set_source(paint)
        cr.new_path()
        cr.arc(256, 256, 150, a, b)
        cr.stroke()
    glow = cairo.RadialGradient(256, 256, 0, 256, 256, 86)
    glow.add_color_stop_rgba(0, *logo_rgb(LOGO_CORE), 0.55)
    glow.add_color_stop_rgba(1, *logo_rgb(LOGO_CORE), 0.0)
    cr.set_source(glow)
    cr.new_path()
    cr.arc(256, 256, 86, 0, 2 * math.pi)
    cr.fill()
    cr.set_source_rgb(*logo_rgb(LOGO_CORE))
    cr.new_path()
    cr.arc(256, 256, 30, 0, 2 * math.pi)
    cr.fill()
    cr.set_source_rgba(*logo_rgb(LOGO_RING), 0.35)
    cr.set_line_width(6)
    cr.new_path()
    cr.arc(256, 256, 30, 0, 2 * math.pi)
    cr.stroke()
    cr.pop_group_to_source()
    cr.paint_with_alpha(alpha)
    cr.restore()
