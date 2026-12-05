def lid_read():
    """What the running systemd-logind does for the lid and the power button: {"battery": ..., "ac": ..., "button": ...}.
    None when logind cannot be asked."""
    done = logind_tool("busctl", "get-property", *LOGIND, *LID_SOURCES.values())
    values = re.findall(r'^s "([^"]*)"$', done.stdout, re.M)
    if done.returncode != 0 or len(values) != len(LID_SOURCES):
        return None
    return dict(zip(LID_SOURCES, values))
