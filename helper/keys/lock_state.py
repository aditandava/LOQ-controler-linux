def lock_state(name):
    """True or False from the keyboard LEDs (on when any keyboard shows it on). None when no keyboard has the LED."""
    shown = []
    for path in LED_DIR.glob(f"*::{KEY_LOCKS[name][0]}"):
        text = (safe_read(path / "brightness") or "").strip()
        if text.isdigit():
            shown.append(int(text) > 0)
    return any(shown) if shown else None
