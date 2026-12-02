def paint_turned(cr, surface, width, height, turn):
    """Draws a baked layer turned by `turn` radians round the middle of the fan."""
    cr.save()
    cr.translate(width / 2, height / 2)
    cr.rotate(turn)
    cr.set_source_surface(surface, -width / 2, -height / 2)
    cr.paint()
    cr.restore()


