def scale_picture(source, target):
    """A smaller copy, so that large wallpapers do not slow the window down."""
    from gi.repository import GdkPixbuf
    picture = GdkPixbuf.Pixbuf.new_from_file_at_scale(str(source), 1600, 1200, True)
    picture.savev(str(target), "png", [], [])


