def gpu_action(pick, state):
    """What a GPU button does: ("none" | "blocked" | "mux" | "igpu" | "envy" | "envy_dgpu", message)."""
    if state.get("unsupported"):
        return "blocked", state["unsupported"]
    current = selected_gpu(state)
    auto = pick == "hybrid" and state.get("igpu") == "auto" and not state["dgpu"]
    if pick == current and not auto:
        return "none", f"Already set to {GPU_LABELS[pick]}."
    if nvidia_missing(state):
        # With a firmware mode the helper can try to bring the card back
        if pick == "hybrid" and state.get("igpu"):
            return "igpu", ""
        return "blocked", NVIDIA_MISSING_HINT
    if pick == "integrated" and (state["dgpu"] or state["pending"] == "dgpu"):
        return "blocked", "The screen needs NVIDIA right now. Pick Hybrid and reboot first."
    if pick == "dgpu":
        if state.get("igpu_pending") or (current == "integrated" and not state["dgpu"]):
            return "blocked", "Pick Hybrid and reboot first, then pick dGPU only."
        if state.get("mux") is False:  # no firmware screen switch: envycontrol's nvidia mode
            return ("blocked", NO_DGPU_HINT) if no_dgpu_route(state) else ("envy_dgpu", "")
        return "mux", ""
    if pick == "hybrid" and (state["dgpu"] or state["pending"]):
        return "mux", ""
    # Changing the envycontrol setting back rebuilds the boot image
    if pick == "hybrid" and state["config"] not in ("hybrid", None):
        return "envy", ""
    return ("igpu" if state.get("igpu") else "envy"), ""
