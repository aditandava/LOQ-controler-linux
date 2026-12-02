def helper(*args, timeout=120):
    """Run the root helper through polkit. timeout=None means never interrupt it."""
    if not os.path.exists(HELPER):
        raise ActionError("Root helper is missing. Run the installer again.")
    code, out, err = run(["pkexec", HELPER, *args], timeout=timeout)
    if code == 0:
        return out
    log(f"helper {' '.join(args)} -> code {code}: {err or out}")
    if code == 126:
        raise ActionError("Authentication was cancelled.")
    if code == 127:
        raise ActionError(err or "Not authorised. Is a polkit agent running?")
    raise ActionError(err or out or f"Helper failed with code {code}.")


