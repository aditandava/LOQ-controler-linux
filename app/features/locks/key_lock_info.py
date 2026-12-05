def key_lock_info():
    """{"caps": "1"|"0", "num": ...} from the keyboard LEDs. A lock without an LED is left out.
    A lock is on when any keyboard shows it on."""
    found = {}
    for name, led in KEY_LOCK_LEDS.items():
        values = [read_int(p / "brightness") for p in (SYS / "class/leds").glob(f"*::{led}")]
        values = [v for v in values if v is not None]
        if values:
            found[name] = "1" if any(values) else "0"
    return found
