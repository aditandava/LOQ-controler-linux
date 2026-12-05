LID_SLOW = {"at": 0.0, "hibernate": False, "hypr": None}


def hyprland_lid_rule():
    """The Hyprland config file with its own lid or power-button rule (a bind on the Lid Switch or XF86PowerOff), or None."""
    root = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "hypr"
    for path in sorted(root.rglob("*.conf"))[:60]:
        for line in (read(path) or "").splitlines():
            if re.match(r"\s*bind\w*\s*=.*(switch:|XF86PowerOff)", line):
                return path.name
    return None


def lid_slow_facts():
    """Things that rarely change and cost a process or a file scan: looked up again every 30 s."""
    now = time.monotonic()
    if now - LID_SLOW["at"] > LID_SLOW_SECONDS:
        code, out, _ = run(["busctl", "call", *LOGIND_BUS, "CanHibernate"], timeout=3)
        LID_SLOW.update(at=now, hibernate=code == 0 and re.search(r'"(yes|challenge)"', out) is not None,
                        hypr=hyprland_lid_rule())
    return LID_SLOW
