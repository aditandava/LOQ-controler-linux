def wallpaper_pixels(path, size=48):
    """The wallpaper shrunk to about size x size, as a list of (r, g, b). [] when it cannot be read."""
    try:
        from PIL import Image
        with Image.open(path) as image:
            image = image.convert("RGB")
            image.thumbnail((size, size))
            # getdata() is going away in Pillow 14; its replacement does not exist in older versions
            return list(getattr(image, "get_flattened_data", image.getdata)())
    except Exception:
        pass  # no Pillow, or a picture it cannot open: try GdkPixbuf, which LOQ Center already needs
    try:
        import gi
        gi.require_version("GdkPixbuf", "2.0")
        from gi.repository import GdkPixbuf
        pixbuf = GdkPixbuf.Pixbuf.new_from_file_at_scale(str(path), size, size, True)
        data, step = pixbuf.get_pixels(), pixbuf.get_n_channels()
        row = pixbuf.get_rowstride()
        return [tuple(data[y * row + x * step: y * row + x * step + 3])
                for y in range(pixbuf.get_height()) for x in range(pixbuf.get_width())]
    except Exception:
        return []
