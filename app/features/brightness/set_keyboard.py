def set_keyboard(level):
    info = keyboard_info()
    if not info:
        raise ActionError("No keyboard backlight found.")
    set_led(info["name"], int(level))
    return f"Keyboard light: {level}"


