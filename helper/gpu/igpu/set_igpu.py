def set_igpu(method, mode):
    # The reply is not a reliable yes or no, so read the mode back
    gamezone(method, IGPU_SET, IGPU_MODES[mode])
    if igpu_state(method) != mode:
        raise Fail(f"The firmware did not accept the {mode} mode. {BIOS_HINT}")


def integrated_blocker():
    """Why turning NVIDIA off could leave a black screen, or None."""
    if panel_on_nvidia():
        return "Blocked: the built-in screen is wired to NVIDIA. Switch to Hybrid and reboot first."
    if safe_read(MUX_PENDING) == "dgpu" or mux_firmware()[1] == "dgpu":
        return "Blocked: dGPU only is selected for the next boot. Pick Hybrid and reboot first."
    return None


def unsupported_graphics():
    """Why graphics modes cannot be switched on this laptop, or None."""
    if NO_IGPU_CPUS.search(safe_read(CPUINFO) or ""):
        return NO_IGPU_MESSAGE
    displays = [safe_read(dev / "vendor") for dev in (SYS / "bus/pci/devices").glob("*")
                if (safe_read(dev / "class") or "").startswith("0x03")]
    # Two display chips and neither is NVIDIA: for example the LOQ with an Intel Arc card
    if len(displays) > 1 and "0x10de" not in displays:
        return OTHER_CARD_MESSAGE
    return None


