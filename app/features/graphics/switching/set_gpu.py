def set_gpu(mode):
    return helper("gpu", mode, timeout=None)


def set_mux(mode):
    return helper("gpu", "mux", mode, timeout=None)


def set_envy_dgpu():
    return helper("gpu", "nvidia", timeout=None)


GPU_LABELS = {"integrated": "Integrated", "hybrid": "Hybrid", "dgpu": "dGPU only"}


def firmware_mux():
    """True when the firmware has a switchable screen (MUX), False when it has none, None when
    it could not be asked."""
    try:
        answer = json.loads(helper("watch", "mux", timeout=15))
    except (ActionError, ValueError):
        return None
    supported = answer.get("supported") if isinstance(answer, dict) else None
    return None if supported is None else bool(supported)


