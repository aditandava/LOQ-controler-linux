def lock_devices(name):
    """The /dev/input/event* nodes of the keyboards that have this lock's LED. Built-in keyboard first, USB ones after."""
    found = []
    for led in LED_DIR.glob(f"*::{KEY_LOCKS[name][0]}"):
        real = led.resolve()  # .../input/inputN/inputN::capslock; the event node is next to it
        for event in real.parent.glob("event*"):
            found.append((".usb" in str(real) or "/usb" in str(real), event.name))
    return [Path("/dev/input") / node for _usb, node in sorted(found)]
