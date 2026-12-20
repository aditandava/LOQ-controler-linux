if __name__ == "__main__" and sys.argv[1:] == ["--apply"]:
    profs, slot = load_state()
    profile = hyde_profile() if load_hyde_auto() else profs[slot]
    if not profile:
        sys.exit("Theme colours not found.")
    print(send_rgb(profile))
elif __name__ == "__main__" and sys.argv[1:] == ["--hyde-sync"]:
    try:
        print(hyde_sync_headless())
    except RGBError as err:
        print(f"Wallpaper sync: {err}", file=sys.stderr)
        sys.exit(1)


elif __name__ == "__main__" and sys.argv[1:2] == ["--wallpaper-sync"]:
    # One run by hand or from a hook: --wallpaper-sync [picture]. Always remakes theme.css.
    try:
        print(wallpaper_sync_once(sys.argv[2] if len(sys.argv) > 2 else None, force=True))
    except RGBError as err:
        print(f"Wallpaper sync: {err}", file=sys.stderr)
        sys.exit(1)
elif __name__ == "__main__" and sys.argv[1:] == ["--wallpaper-watch"]:
    wallpaper_watch()
