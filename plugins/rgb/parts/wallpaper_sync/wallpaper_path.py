# ---- Wallpaper sync: for desktops where HyDE is not the one changing the wallpaper
# (Caelestia, swww, hyprpaper, swaybg ...). HyDE keeps working exactly as before.

STATE_DIR = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local" / "state")

# One line with a picture path: lets any other wallpaper tool be followed with a one-line hook.
WALLPAPER_HINT = CONFIG_DIR / "loq-center" / "wallpaper_path"

IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".gif", ".tif", ".tiff"}


def _session_env():
    """hyprctl and swww need the session's variables, which a systemd user service lacks."""
    env = dict(os.environ)
    runtime = env.get("XDG_RUNTIME_DIR") or f"/run/user/{os.getuid()}"
    env.setdefault("XDG_RUNTIME_DIR", runtime)
    if not env.get("HYPRLAND_INSTANCE_SIGNATURE"):
        try:
            newest = max((p for p in (Path(runtime) / "hypr").iterdir() if p.is_dir()),
                         key=lambda p: p.stat().st_mtime)
            env["HYPRLAND_INSTANCE_SIGNATURE"] = newest.name
        except (OSError, ValueError):
            pass
    if not env.get("WAYLAND_DISPLAY"):
        try:
            sockets = sorted(p.name for p in Path(runtime).glob("wayland-*") if not p.name.endswith(".lock"))
            env["WAYLAND_DISPLAY"] = sockets[0] if sockets else "wayland-1"
        except OSError:
            env["WAYLAND_DISPLAY"] = "wayland-1"
    return env


def _tool_text(*cmd):
    """What a wallpaper tool prints, or "" when it is missing or not running."""
    try:
        done = subprocess.run(cmd, capture_output=True, text=True, timeout=2, env=_session_env())
        return done.stdout if done.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def _line_of(path):
    try:
        return Path(path).read_text().strip().splitlines()[0].strip()
    except (OSError, IndexError):
        return ""


def _from_swww():
    # "DP-1: 1920x1080, scale: 1, currently displaying: image: /path/pic.png"
    for line in _tool_text("swww", "query").splitlines():
        m = re.search(r"image:\s*(/.+?)\s*$", line)
        if m:
            return m.group(1)
    return ""


def _from_hyprpaper():
    # "DP-1 = /path/pic.png"
    for line in _tool_text("hyprctl", "hyprpaper", "listactive").splitlines():
        m = re.search(r"=\s*(/.+?)\s*$", line)
        if m:
            return m.group(1)
    return ""


def _from_swaybg():
    m = re.search(r"(?:^|\s)(?:-i|--image)\s+(/\S+)", _tool_text("pgrep", "-a", "swaybg"))
    return m.group(1) if m else ""


def current_wallpaper():
    """The picture on the desktop now (a Path), or None. The first source that answers wins."""
    sources = (
        lambda: os.environ.get("LOQ_WALLPAPER", ""),
        lambda: _line_of(WALLPAPER_HINT),
        lambda: _line_of(STATE_DIR / "caelestia" / "wallpaper" / "path.txt"),  # Caelestia
        _from_swww,
        _from_hyprpaper,
        _from_swaybg,
    )
    for source in sources:
        path = Path(source()).expanduser() if source() else None
        if path and path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES:
            return path
    return None


def wallpaper_stamp(path):
    """When this wallpaper was put on the desktop, as well as it can be told."""
    stamps = []
    for probe in (path, STATE_DIR / "caelestia" / "wallpaper" / "path.txt", WALLPAPER_HINT):
        try:
            stamps.append(Path(probe).stat().st_mtime)
        except OSError:
            pass
    return max(stamps) if stamps else 0.0
