def hyde_sync_headless():
    """Called by HyDE after every theme / wallpaper / mode change (see assets/loq-center.dcol)."""
    if not load_hyde_auto():
        return "Wallpaper sync is off."
    profile = hyde_profile()
    if not profile:
        return "Theme colours not found."
    return send_rgb(profile)
