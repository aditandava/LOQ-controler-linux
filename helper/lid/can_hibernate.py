def can_hibernate():
    """True when logind says this machine can hibernate (swap is set up and resume= is on the boot line)."""
    done = logind_tool("busctl", "call", *LOGIND, "CanHibernate")
    return done.returncode == 0 and re.search(r'"(yes|challenge)"', done.stdout) is not None
