def firmware_igpu():
    """The firmware's iGPU mode ("integrated", "hybrid" or "auto"), None without it."""
    try:
        answer = helper("watch", "igpu", timeout=15)
    except ActionError:
        return None
    return answer if answer in ("integrated", "hybrid", "auto") else None


# Ryzen processors sold without built-in graphics (used in some LOQ 15ARP9)
NO_IGPU_CPUS = re.compile(r"Ryzen (5 7235|7 7435)HS?\b")


def unsupported_graphics():
    """Why graphics modes cannot be switched on this laptop, or None."""
    if NO_IGPU_CPUS.search(read(PROC / "cpuinfo") or ""):
        return ("This processor has no built-in graphics, so the screen stays on the "
                "graphics card and there is no other mode to switch to.")
    displays = [read(dev / "vendor") for dev in (SYS / "bus/pci/devices").glob("*")
                if (read(dev / "class") or "").startswith("0x03")]
    # Two display chips and neither is NVIDIA: for example the LOQ with an Intel Arc card
    if len(displays) > 1 and "0x10de" not in displays:
        return "Mode switching works only with NVIDIA graphics cards."
    return None


