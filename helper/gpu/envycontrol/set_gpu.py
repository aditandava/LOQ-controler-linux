def set_gpu(mode):
    if mode not in GPU_MODES:
        raise Fail("Unknown GPU mode.")
    if not Path(ENVYCONTROL).exists():
        raise Fail("envycontrol is not installed.")
    blocker = integrated_blocker() if mode == "integrated" else None
    if blocker:
        raise Fail(blocker)
    envy_switch(mode, GPU_MODES[mode])


def set_envy_dgpu():
    """dGPU only on a laptop with no firmware screen switch: the envycontrol nvidia mode."""
    if not Path(ENVYCONTROL).exists():
        raise Fail("envycontrol is not installed.")
    reason = unsupported_graphics()
    if reason:
        raise Fail(f"{reason} Nothing was changed.")
    if mux_unreachable():
        raise Fail("The firmware could not be asked about its screen switch (check that "
                   "acpi_call is loaded). Nothing was changed.")
    if mux_firmware()[0] is not None:
        raise Fail("This laptop has a firmware screen switch, so dGPU only uses that.")
    blocker = dgpu_blocker(check_modeset=False)  # envycontrol sets the driver up itself
    if blocker:
        raise Fail(f"{blocker} Nothing was changed.")
    envy_switch("nvidia")


