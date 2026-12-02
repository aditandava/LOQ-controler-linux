def graphics_state(known=None):
    """Pass the last state as `known` to reuse its firmware answer (no root helper call)."""
    pending = read(MUX_PENDING)
    igpu_pending = read(IGPU_PENDING)
    return {"config": gpu_mode(), "dgpu": panel_on_nvidia(),
            "unsupported": unsupported_graphics(),
            "present": nvidia_state() != "off",
            "pending": pending if pending in ("hybrid", "dgpu") else None,
            "igpu": firmware_igpu() if known is None else known.get("igpu"),
            "mux": firmware_mux() if known is None else known.get("mux"),
            "igpu_pending": igpu_pending if igpu_pending in ("integrated", "hybrid") else None}


def nvidia_missing(state):
    """NVIDIA is not there and neither this app nor envycontrol turned it off."""
    return (state.get("present") is False and state["config"] != "integrated"
            and not state["dgpu"] and not state.get("igpu_pending")
            and state.get("igpu") != "integrated")


NVIDIA_MISSING_HINT = ("NVIDIA was not found. Set Graphics Device in the BIOS (F2) to the "
                       "Dynamic / switchable option, then reboot.")


NO_DGPU_HINT = ("dGPU only needs the firmware screen switch (is acpi_call loaded?) or the "
                "optional tool envycontrol. This laptop has neither right now.")


