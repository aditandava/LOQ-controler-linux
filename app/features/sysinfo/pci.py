# ------------------------------------------------------------------- PCI device names
# The System tab names the GPU, Wi-Fi chip and so on from the pci.ids list that ships with the
# system. Only sysfs and that text file are read: a sleeping NVIDIA GPU is never woken up.

PCI_IDS_FILES = ("/usr/share/hwdata/pci.ids", "/usr/share/misc/pci.ids", "/usr/share/pci.ids")
PCI_SHORT = {"Intel Corporation": "Intel", "NVIDIA Corporation": "NVIDIA",
             "Advanced Micro Devices, Inc. [AMD/ATI]": "AMD", "Advanced Micro Devices, Inc. [AMD]": "AMD",
             "Realtek Semiconductor Co., Ltd.": "Realtek", "MEDIATEK Corp.": "MediaTek"}


def pci_names(vendor, device, sub_vendor="", sub_device=""):
    """Looks the ids (lower case hex, no 0x) up in pci.ids.

    Returns a dict with vendor, device, sub_vendor and subsystem; None for what is not listed."""
    found = {"vendor": None, "device": None, "sub_vendor": None, "subsystem": None}
    for name in PCI_IDS_FILES:
        try:
            handle = open(name, encoding="utf-8", errors="replace")
        except OSError:
            continue
        with handle:
            in_vendor = in_device = False
            for line in handle:
                if not line.strip() or line[0] == "#":
                    continue
                if line[0] != "\t":
                    if line.startswith("C "):  # the device class list starts here: nothing more to find
                        break
                    current = line[:4]
                    if current == vendor:
                        found["vendor"] = line[6:].strip()
                    if sub_vendor and current == sub_vendor:
                        found["sub_vendor"] = line[6:].strip()
                    in_vendor, in_device = current == vendor, False
                elif line[1] != "\t":
                    if in_vendor:
                        in_device = line[1:5] == device
                        if in_device:
                            found["device"] = line[7:].strip()
                elif in_device and sub_vendor and line[2:6] == sub_vendor and line[7:11] == sub_device:
                    found["subsystem"] = line[13:].strip()
        return found
    return found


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
