def _copy_profile(p):
    return {
        "colors": _clean_colors(p.get("colors")),
        "effect": p.get("effect", "Static") if p.get("effect") in EFFECTS else "Static",
        "brightness": int(p.get("brightness", 2)) if p.get("brightness") in (1, 2) else 2,
        "speed": int(p.get("speed", 1)) if p.get("speed") in (1, 2, 3, 4) else 1,
    }


def load_state():
    try:
        data = json.loads(RGB_JSON.read_text())
        if not isinstance(data, dict):  # a JSON list, string or number
            raise ValueError("rgb.json is not an object")
        raw = data.get("profiles", [])
        if not isinstance(raw, list):
            raw = []
        profiles = [_copy_profile(p) for p in raw[:4] if isinstance(p, dict)]
        while len(profiles) < 4:
            profiles.append(_copy_profile(EMPTY_PROFILE))
        active = int(data.get("active", 0))
        return profiles, active if 0 <= active < 4 else 0
    except (OSError, ValueError, TypeError, AttributeError, OverflowError, RecursionError):
        return [_copy_profile(EMPTY_PROFILE) for _ in range(4)], 0


