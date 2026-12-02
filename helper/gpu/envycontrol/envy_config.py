def envy_config():
    """What envycontrol has set up ("integrated", "hybrid" or "nvidia"), None without it."""
    if not Path(ENVYCONTROL).exists():
        return None
    return envy("--query").stdout.strip() or None


def envy_switch(mode, extra=()):
    """Runs envycontrol and checks that it really did what was asked."""
    for sig in (signal.SIGHUP, signal.SIGINT, signal.SIGTERM, signal.SIGPIPE):
        signal.signal(sig, signal.SIG_IGN)
    done = envy("-s", mode, *extra)
    output = f"{done.stdout}\n{done.stderr}"
    errors = [line for line in output.splitlines() if "ERROR" in line]
    now = envy("--query").stdout.strip()
    if done.returncode != 0 or errors or now != mode:
        detail = "\n".join(errors or output.strip().splitlines()[-8:])
        raise Fail(f"GPU switch had a problem. Do not reboot until it is fixed.\n{detail}\n"
                   "To go back: sudo envycontrol -s hybrid")
    print(f"GPU mode set to {mode}. Reboot to apply.")


