def dgpu_blocker(check_modeset=True):
    """Why dGPU only could leave a black screen right now, or None.

    The envycontrol route passes check_modeset=False: it sets nvidia_drm up for the next boot."""
    if check_modeset and safe_read(SYS / "module/nvidia_drm/parameters/modeset") != "Y":
        return ("The NVIDIA display driver is not ready (nvidia_drm modeset is not on). "
                "The screen could stay black.")
    words = (safe_read(CMDLINE) or "").split()
    if "nomodeset" in words:
        return "The kernel option nomodeset is set. Remove it and reboot first."
    if Path(ENVYCONTROL).exists() and envy("--query").stdout.strip() == "integrated":
        return "NVIDIA is set to Integrated (off). Switch to Hybrid, reboot, then try again."
    method = igpu_method()
    if method:
        mode = igpu_state(method)
        if mode != "hybrid":
            label = {"integrated": "Integrated (NVIDIA off)", "auto": "Auto (NVIDIA can switch off)"}
            return (f"The firmware GPU mode is {label.get(mode, 'not Hybrid')}. "
                    "Switch to Hybrid, reboot, then try again.")
    return None


