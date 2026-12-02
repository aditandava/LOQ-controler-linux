def mode_row(choices):
    """Always the same order: Quiet, Balanced, Performance, Max power, Cooling, Ultra saver."""
    quiet = next((c for c in ("low-power", "quiet") if c in choices), None)
    row = [quiet] if quiet else []
    row += [c for c in ("balanced", "performance") if c in choices]
    if "max-power" in choices or "performance" in choices:
        row.append("max-power")
    return row + ["cooling", "ultra-saver"]


def usable_profiles(options, source):
    """The modes worth offering for "ac" or "battery"."""
    return [p for p in options if source != "battery" or p not in CHARGER_ONLY]


def _profile_result(choices, current):
    state = override_state(current)
    row = mode_row(choices)
    active = state.get("mode", "cooling") if state else current
    if active in ("low-power", "quiet"):
        active = row[0]
    return {"options": row, "active": active,
            "fans_direct": bool(state and state.get("fans_direct"))}


