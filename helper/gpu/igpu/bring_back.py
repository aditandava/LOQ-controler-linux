def bring_back(method):
    """Hybrid is set but the card is not there: tell the firmware and look again."""
    gamezone(method, IGPU_NOTIFY, 0)
    time.sleep(5)
    safe_write(SYS / "bus/pci/rescan", "1")
    time.sleep(2)
    if not nvidia_pci():
        print("NVIDIA is not back yet. If it is still missing after a reboot, set Graphics "
              "Device in the BIOS (F2) to the Dynamic / switchable option.")


def nvidia_pci():
    return [dev for dev in sorted((SYS / "bus/pci/devices").glob("*"))
            if safe_read(dev / "vendor") == "0x10de"]


def nvidia_modules():
    names = [line.split()[0] for line in (safe_read(PROC_MODULES) or "").splitlines()]
    return [name for name in NVIDIA_MODULES if name in names]


def nvidia_in_use():
    """True while any driver still holds the NVIDIA display device."""
    return bool(nvidia_modules()) or any(
        (safe_read(dev / "class") or "").startswith("0x03") and (dev / "driver").exists()
        for dev in nvidia_pci())


