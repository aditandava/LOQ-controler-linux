def wait_for_lock(name, want, seconds=1.5):
    """True once the keyboard LEDs show `want`."""
    deadline = time.monotonic() + seconds
    while True:
        if lock_state(name) == want:
            return True
        if time.monotonic() > deadline:
            return False
        time.sleep(0.05)


def set_lock(name, value):
    """Turns Caps Lock or Num Lock on ("1") or off ("0"). It presses the key once on a real keyboard, only when
    needed, and waits for the keyboard LED to confirm. A second keyboard is tried only when the first did not react."""
    if name not in KEY_LOCKS or value not in ("0", "1"):
        raise Fail("Unknown lock or value.")
    want = value == "1"
    now = lock_state(name)
    if now is None:
        raise Fail("No keyboard light shows this lock, so its state cannot be checked.")
    if now == want:
        return
    devices = lock_devices(name)
    if not devices:
        raise Fail("Could not find the keyboard's input device.")
    for node in devices:
        if inject_key(node, KEY_LOCKS[name][1]) and wait_for_lock(name, want):
            print(f"{name} lock: {'on' if want else 'off'}")
            return
    raise Fail("The key press reached the keyboard but the lock did not change.")
