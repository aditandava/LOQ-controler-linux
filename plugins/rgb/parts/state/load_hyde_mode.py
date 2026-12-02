def load_hyde_mode():
    """"off", "light" or "dark" (default: "light")."""
    try:
        data = json.loads(RGB_JSON.read_text())
        mode = data.get("hyde_mode")
        if mode in [value for value, _label in HYDE_MODE_OPTS]:
            return mode
        # Settings saved by the older on/off switch.
        return "light" if data.get("hyde_auto", True) else "off"
    except (OSError, ValueError, TypeError, AttributeError):
        return "light"


def load_hyde_auto():
    """True when the keyboard colours follow HyDE on every theme or wallpaper change."""
    return load_hyde_mode() != "off"


def load_hyde_brightness():
    """Brightness used while HyDE sync is on. Kept apart from the profiles."""
    try:
        return 1 if json.loads(RGB_JSON.read_text()).get("hyde_brightness") == 1 else 2
    except (OSError, ValueError, TypeError, AttributeError):
        return 2


