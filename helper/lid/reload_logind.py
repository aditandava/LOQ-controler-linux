def reload_logind():
    """Makes systemd-logind re-read its settings. SIGHUP is the supported way: no session is touched."""
    done = logind_tool("systemctl", "kill", "-s", "HUP", "systemd-logind")
    if done.returncode != 0:
        raise Fail(f"Could not reload systemd-logind: {done.stderr.strip() or done.stdout.strip()}")


def wait_for_lid(wanted, seconds=4.0):
    """True once the running logind reports `wanted`. It re-reads its files a moment after SIGHUP."""
    deadline = time.monotonic() + seconds
    while True:
        if lid_read() == wanted:
            return True
        if time.monotonic() > deadline:
            return False
        time.sleep(0.2)
