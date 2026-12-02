def run_daemon(stop=lambda: False, interval=3.0, wait=90.0):
    """Applies the saved settings whenever the charger is plugged in or unplugged."""
    last, pending = None, None
    started = time.monotonic()
    while not stop():
        ready = ensure_session_env() or not have("hyprctl")
        source = power_source()
        if source is not None and source != last:
            last, pending = source, source
        if pending:
            if not load_auto()["enabled"]:
                pending = None
            elif ready or time.monotonic() - started > wait:
                try:
                    print(apply_auto(pending), flush=True)
                except ActionError as err:
                    print(f"{SWITCH_NAME}: {err}", file=sys.stderr, flush=True)
                pending = None
        time.sleep(interval)
    return 0


