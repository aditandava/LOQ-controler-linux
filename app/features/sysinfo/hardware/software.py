# --------------------------------------------------------- system information: software

OS_RELEASE = Path("/etc/os-release")


def os_rows():
    """Operating system, kernel and desktop session."""
    release = {}
    try:
        for line in OS_RELEASE.read_text().splitlines():
            key, _, value = line.partition("=")
            release[key] = value.strip().strip('"')
    except OSError:
        pass
    session = os.environ.get("XDG_SESSION_TYPE")
    desktop = os.environ.get("XDG_CURRENT_DESKTOP")
    rows = [("System", release.get("PRETTY_NAME")), ("Kernel", os.uname().release),
            ("Desktop", " · ".join(p for p in (desktop, session) if p) or None)]
    return [(label, value) for label, value in rows if value]


