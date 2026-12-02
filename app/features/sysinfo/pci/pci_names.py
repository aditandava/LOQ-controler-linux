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


