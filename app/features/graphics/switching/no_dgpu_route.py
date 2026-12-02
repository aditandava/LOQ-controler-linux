def no_dgpu_route(state):
    """True when the firmware has no screen switch and envycontrol is missing too."""
    return state.get("mux") is False and state.get("config") is None


def selected_gpu(state):
    if state["pending"] or state.get("igpu_pending"):
        return state["pending"] or state["igpu_pending"]
    if nvidia_missing(state):
        return "integrated"
    if state["dgpu"]:
        return "dgpu"
    if state.get("igpu") == "integrated":
        return "integrated"
    # envycontrol's own "nvidia" mode is dGPU only. No envycontrol, or a value that is not
    # one of its modes, and a screen that is not on NVIDIA means plain hybrid
    if state["config"] == "nvidia":
        return "dgpu"
    return state["config"] if state["config"] in ("integrated", "hybrid") else "hybrid"


