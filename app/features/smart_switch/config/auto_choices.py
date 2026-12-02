def auto_choices(key, source, options, saved=None):
    """The (value, label) pairs one drop-down offers, without "Keep"."""
    if key == "profile":
        return [(p, PROFILE_LABELS.get(p, p)) for p in usable_profiles(options["profile"], source)]
    if key == "refresh":
        return [(r, f"{r} Hz") for r in options["refresh"]]
    if key == "idle":
        return [(k, v[0]) for k, v in IDLE_PRESETS.items()] if options["idle"] else []
    if not options["brightness"]:
        return []
    levels = set(AUTO_BRIGHTNESS) | ({saved} if saved else set())
    return [(b, f"{b}%") for b in sorted(levels)]


def power_source():
    ac = on_ac()
    return None if ac is None else ("ac" if ac else "battery")


