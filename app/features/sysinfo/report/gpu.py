# -------------------------------------------------------------- system report: graphics

def gpu_rows():
    """Every graphics chip: name, driver and memory. NVIDIA memory is read on request only."""
    gpus = [d for d in pci_devices() if d["class"].startswith("03")]
    rows = []
    for number, dev in enumerate(gpus, 1):
        suffix = f" {number}" if len(gpus) > 1 else ""
        names = pci_names(dev["vendor"], dev["device"], dev["sub_vendor"], dev["sub_device"])
        asleep = read(dev["path"] / "power/runtime_status") == "suspended"
        memory = None
        if dev["vendor"] == "10de":
            memory = "Asleep: press “Read NVIDIA memory”" if asleep else "Press “Read NVIDIA memory”"
        elif dev["vendor"] == "1002" and not asleep:
            vram = read_int(dev["path"] / "mem_info_vram_total")
            memory = f"{vram / 2 ** 30:.1f} GB" if vram and vram >= 2 ** 30 else (
                f"{vram / 2 ** 20:.0f} MB (the rest is shared with RAM)" if vram else None)
        elif dev["vendor"] == "8086":
            memory = "Shared with system RAM"
        board = " ".join(p for p in (names["sub_vendor"], names["subsystem"]) if p) or None
        rows += [(f"Graphics{suffix}", pci_label(dev)), (f"  Driver{suffix}", dev["driver"]),
                 (f"  Video memory{suffix}", memory), (f"  Board{suffix}", board),
                 (f"  Power state{suffix}", read(dev["path"] / "power/runtime_status") if dev["vendor"] == "10de" else None)]
    return [(label, value) for label, value in rows if value]


