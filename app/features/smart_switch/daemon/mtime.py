def _mtime(path):
    try:
        return path.stat().st_mtime
    except OSError:
        return 0


def ensure_session_env():
    """A process started early may lack the variables hyprctl and hypridle need. Find them.

    Returns True when a Hyprland session was found."""
    runtime = os.environ.get("XDG_RUNTIME_DIR") or f"/run/user/{os.getuid()}"
    os.environ["XDG_RUNTIME_DIR"] = runtime
    base = Path(runtime)
    signature = os.environ.get("HYPRLAND_INSTANCE_SIGNATURE", "")
    if not signature or not (base / "hypr" / signature / ".socket.sock").exists():
        found = sorted((base / "hypr").glob("*/.socket.sock"), key=_mtime)
        if found:
            os.environ["HYPRLAND_INSTANCE_SIGNATURE"] = found[-1].parent.name
        else:
            os.environ.pop("HYPRLAND_INSTANCE_SIGNATURE", None)
    if not os.environ.get("WAYLAND_DISPLAY"):
        sockets = sorted(p.name for p in base.glob("wayland-[0-9]") if p.is_socket())
        if sockets:
            os.environ["WAYLAND_DISPLAY"] = sockets[0]
    return bool(os.environ.get("HYPRLAND_INSTANCE_SIGNATURE"))


