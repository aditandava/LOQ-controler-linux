def short_device(name):
    """'GA107M [GeForce RTX 3050 Ti Mobile]' becomes 'GeForce RTX 3050 Ti Mobile'."""
    if name and "[" in name and name.rstrip().endswith("]"):
        return name[name.rindex("[") + 1:-1]
    return name


def pci_devices():
    """Every PCI device with its ids, class and driver (read from sysfs only)."""
    found = []
    for dev in sorted((SYS / "bus/pci/devices").glob("*")):
        ids = [(read(dev / name) or "").removeprefix("0x").lower()
               for name in ("vendor", "device", "class", "subsystem_vendor", "subsystem_device")]
        if not ids[0] or not ids[1]:
            continue
        driver = dev / "driver"
        found.append({"path": dev, "vendor": ids[0], "device": ids[1], "class": ids[2],
                      "sub_vendor": ids[3], "sub_device": ids[4],
                      "driver": os.path.basename(os.readlink(driver)) if driver.is_symlink() else None})
    return found


def pci_label(dev):
    """'NVIDIA GeForce RTX 3050 Ti Mobile'; the plain ids when the list does not know the device."""
    names = pci_names(dev["vendor"], dev["device"])
    vendor = PCI_SHORT.get(names["vendor"], names["vendor"])
    device = short_device(names["device"])
    if vendor and device:
        return f"{vendor} {device}"
    return device or vendor or f"PCI device {dev['vendor']}:{dev['device']}"
