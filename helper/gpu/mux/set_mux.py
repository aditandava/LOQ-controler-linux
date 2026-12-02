def set_mux(mode):
    if mode not in MUX_MODES:
        raise Fail("Unknown display mode.")
    reason = unsupported_graphics()
    if reason:
        raise Fail(f"{reason} Nothing was changed.")
    method, firmware = mux_firmware()
    if method is None:
        raise Fail("The firmware did not report a switchable display (check that acpi_call "
                   f"is loaded). Nothing was changed. {BIOS_HINT}")
    screen = panel_mode()
    if firmware is None or screen is None:
        raise Fail(f"Could not read the current display mode. Nothing was changed. {BIOS_HINT}")
    pending = safe_read(MUX_PENDING)
    if pending is None and firmware != screen:
        # Either a change is waiting for a reboot, or this model answers differently
        raise Fail(f"The firmware says {MUX_LABELS[firmware]} but the screen is on "
                   f"{MUX_LABELS[screen]}. Nothing was changed. Reboot first. {BIOS_HINT}")
    if mode == "dgpu":
        blocker = dgpu_blocker()
        if blocker:
            raise Fail(f"{blocker} Nothing was changed.")
    if pending is None and mode == screen:
        print(f"Already in {MUX_LABELS[mode]}.")
        return
    for sig in (signal.SIGHUP, signal.SIGINT, signal.SIGTERM, signal.SIGPIPE):
        signal.signal(sig, signal.SIG_IGN)
    # Remember the request first, so a half finished switch still blocks Integrated
    MUX_PENDING.write_text(mode + "\n")
    MUX_PENDING.chmod(0o644)
    reply = acpi_call(f"{method} 0x0 0x{MUX_SET:02x} b{MUX_MODES[mode]:02x}000000")
    after = mux_read(method, MUX_GET)
    if reply is not None and reply.startswith("Error"):
        if pending:
            MUX_PENDING.write_text(pending + "\n")
        elif after == MUX_MODES[screen]:
            MUX_PENDING.unlink(missing_ok=True)
        raise Fail(f"The firmware refused the switch. {BIOS_HINT}")
    if mode == screen and after == MUX_MODES[mode]:
        MUX_PENDING.unlink(missing_ok=True)
        print(f"Change cancelled. The screen stays on {MUX_LABELS[mode]}.")
        return
    proof = ("The firmware confirms it." if after == MUX_MODES[mode]
             else "The firmware has not confirmed it yet; check again after reboot.")
    print(f"{MUX_LABELS[mode]} requested. {proof} Reboot to apply.")
    if mode == "hybrid" and envy_config() == "nvidia":
        set_gpu("hybrid")  # an old envycontrol dGPU setup: put its driver settings back too


