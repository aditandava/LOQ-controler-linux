def guarded(name, call, *args, limit=None):
    """Runs call(*args) and never lets an error out. Returns True when the call worked.

    The first failure of each `name` goes to the log with its traceback (and every 200th
    after that), so a bug that repeats on every frame cannot fill the log. With `limit`, a
    call that failed that many times in a row is left alone from then on."""
    if limit and FAILURES.get(name, 0) >= limit:
        return False
    try:
        call(*args)
    except Exception:
        count = FAILURES[name] = FAILURES.get(name, 0) + 1
        if count == 1 or count % 200 == 0:
            log(f"{name} failed ({count} in a row): {traceback.format_exc().strip()}")
        if limit and count == limit:
            log(f"{name} stopped after {count} failures in a row")
        return False
    FAILURES.pop(name, None)
    return True


