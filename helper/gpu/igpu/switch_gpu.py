def switch_gpu(mode):
    """The Integrated and Hybrid buttons. Uses the firmware's iGPU only mode when the
    laptop has it, and envycontrol otherwise."""
    if mode not in GPU_MODES:
        raise Fail("Unknown GPU mode.")
    reason = unsupported_graphics()
    if reason:
        raise Fail(f"{reason} Nothing was changed.")
    method = igpu_method()
    if method is None:
        set_gpu(mode)
        return
    if mode == "integrated":
        blocker = integrated_blocker()
        if blocker:
            raise Fail(blocker)
        if not IGPU_SERVICE.exists():
            raise Fail("The startup step for Integrated is missing. Run the installer again.")
    for sig in (signal.SIGHUP, signal.SIGINT, signal.SIGTERM, signal.SIGPIPE):
        signal.signal(sig, signal.SIG_IGN)
    IGPU_TRYING.unlink(missing_ok=True)  # a fresh choice: let the startup step try again
    # The firmware goes first, so a problem with envycontrol cannot keep NVIDIA off
    if igpu_state(method) != mode:
        set_igpu(method, mode)
    IGPU_PENDING.write_text(mode + "\n")
    IGPU_PENDING.chmod(0o644)
    if mode == "hybrid":
        if Path(ENVYCONTROL).exists() and envy("--query").stdout.strip() != "hybrid":
            set_gpu("hybrid")  # the driver was switched off by envycontrol: bring it back too
        elif not nvidia_pci():
            bring_back(method)
    print(f"{mode.capitalize()} selected. Reboot to apply.")


