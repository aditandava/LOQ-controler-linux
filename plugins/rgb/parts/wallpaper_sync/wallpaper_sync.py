HYDE_GRACE_SECONDS = 4  # how long HyDE gets to write theme.css itself after a wallpaper change


def _theme_mtime():
    try:
        return THEME_FILE.stat().st_mtime
    except OSError:
        return 0.0


def make_theme_from_wallpaper(path=None):
    """Writes theme.css from the wallpaper. True when it was written."""
    path = Path(path) if path else current_wallpaper()
    palette = wallpaper_palette(wallpaper_pixels(path)) if path else None
    if palette is None:
        return False
    write_wallpaper_theme(palette)
    return True


def wallpaper_sync_once(path=None, force=False, changed_at=None):
    """Colours from the wallpaper -> theme.css -> keyboard. Returns a short message.

    Without `force`, a theme.css that is newer than the wallpaper change is left alone: HyDE (or
    anything else that owns the theme) already made it, and only the keyboard is updated from it.
    """
    if not load_hyde_auto():
        return "Wallpaper sync is off."
    path = Path(path) if path else current_wallpaper()
    if path is None:
        return "No wallpaper found."
    since = changed_at if changed_at is not None else wallpaper_stamp(path)
    if force or _theme_mtime() < since:
        if not make_theme_from_wallpaper(path):
            return f"Could not read {path.name}."
    return hyde_sync_headless()


def wallpaper_watch():
    """Stays running: follows the wallpaper whichever tool changes it. Started by a user service.

    It also acts when the Off / Light / Dark choice changes, so switching sync on needs no new wallpaper.
    """
    last_picture = None
    last_mode = None
    first = True
    while True:
        path = current_wallpaper()
        picture = (str(path), wallpaper_stamp(path)) if path else None
        mode = load_hyde_mode()
        if picture != last_picture or mode != last_mode:
            new_picture = picture != last_picture
            last_picture, last_mode = picture, mode
            if path is not None:
                changed = time.time()
                if new_picture and not first:  # HyDE rewrites theme.css a moment after the change: let it
                    time.sleep(HYDE_GRACE_SECONDS)
                try:
                    print(wallpaper_sync_once(path, changed_at=changed if new_picture and not first else None),
                          flush=True)
                except RGBError as err:
                    print(f"Wallpaper sync: {err}", file=sys.stderr, flush=True)
                except Exception as err:  # one bad picture must not stop the watcher
                    print(f"Wallpaper sync failed: {err}", file=sys.stderr, flush=True)
            first = False
        time.sleep(load_watch_seconds())  # read each round: a change in the tab applies at once
