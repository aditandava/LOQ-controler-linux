def device_rows():
    """Network and sound chips, named from the PCI list."""
    rows = []
    for dev in pci_devices():
        if dev["class"].startswith("0280"):
            label = "Wi-Fi"
        elif dev["class"].startswith("0200"):
            label = "Ethernet"
        elif dev["class"].startswith("0403") or dev["class"].startswith("0401"):
            label = "Sound"
        else:
            continue
        rows.append((label, pci_label(dev)))
    return rows


