def _cache_shades():
    """The same from HyDE's own wallbash files, for a theme.css without keyboard colours."""
    cache = Path(os.environ.get("HYDE_CACHE_HOME") or os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache")
    if cache.name != "hyde":
        cache = cache / "hyde"
    cfg = Path(os.environ.get("HYDE_CONFIG_HOME") or CONFIG_DIR / "hyde")

    for cand in [cache / "wallbash" / "shell-colors", cache / "wall.dcol",
                 cfg / "wallbash" / "Wall.dcol", cfg / "wallbash" / "theme.dcol"]:
        text = _read(cand)
        if not text:
            continue
        found = {}
        for m in re.finditer(r"(?:wallbash|dcol)_([1-4])xa([1-9])\s*=\s*['\"]?#?([0-9A-Fa-f]{6})['\"]?", text):
            found[(int(m.group(1)), int(m.group(2)))] = f"#{m.group(3).upper()}"
        zones = []
        for group in (1, 2, 3, 4):
            # Shades 3 and 7 are the deep and the bright one (HyDE's light mode swaps them).
            shades = [found[(group, s)] for s in (3, 7) if (group, s) in found]
            if not shades:
                shades = [found[(group, s)] for s in (8, 6, 5, 4) if (group, s) in found][:1]
            if shades:
                zones.append(shades)
        if len(zones) == 4:
            return zones
    return None


