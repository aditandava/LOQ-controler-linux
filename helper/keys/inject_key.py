def inject_key(node, code):
    """Presses and releases one key by writing into a keyboard's own event device. The desktop sees it as typed
    on that keyboard, with that keyboard's lock state and LEDs. True when the kernel took the events."""
    try:
        fd = os.open(node, os.O_WRONLY | os.O_NONBLOCK)
    except OSError:
        return False
    try:
        for value in (1, 0):
            os.write(fd, struct.pack("llHHi", 0, 0, EV_KEY, code, value))
            os.write(fd, struct.pack("llHHi", 0, 0, EV_SYN, 0, 0))
            time.sleep(0.05)
        return True
    except OSError:
        return False
    finally:
        os.close(fd)
