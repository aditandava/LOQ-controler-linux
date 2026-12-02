class Fail(Exception):
    pass


@contextlib.contextmanager
def exclusive(timeout=30):
    """Only one changing action runs at a time (GUI and the Auto watcher can overlap)."""
    with open(HELPER_LOCK, "a") as handle:
        deadline = time.monotonic() + timeout
        while True:
            try:
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.monotonic() > deadline:
                    raise Fail("Another LOQ Center change is still running. Try again in a moment.")
                time.sleep(0.2)
        yield


def read(path):
    return path.read_text().strip()


