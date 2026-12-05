def logind_tool(name, *args, timeout=10):
    """Runs one systemd tool with a clean environment. Raises Fail when it is missing or hangs."""
    exe = find_bin(name)
    if exe is None:
        raise Fail(f"{name} is not installed.")
    try:
        return subprocess.run([exe, *args], capture_output=True, text=True, errors="replace",
                              env=CLEAN_ENV, check=False, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise Fail(f"{name} did not answer in time.")
