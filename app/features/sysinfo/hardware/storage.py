# ---------------------------------------------------------- system information: storage

def storage_rows():
    """Internal drives and USB sticks: model, size and kind."""
    rows = []
    for dev in sorted((SYS / "block").glob("*")):
        if dev.name.startswith(("loop", "ram", "zram", "dm-", "sr", "md", "nbd", "fd")):
            continue
        sectors = read_int(dev / "size")
        if not sectors or sectors * 512 < 10 ** 9:  # empty card readers and tiny virtual disks
            continue
        vendor = read(dev / "device/vendor")
        if vendor and vendor.startswith("0x"):  # a bus id, not a name (virtual disks)
            vendor = None
        model = " ".join(p for p in (vendor, read(dev / "device/model")) if p)
        kind = "NVMe SSD" if dev.name.startswith("nvme") else "HDD" if read(dev / "queue/rotational") == "1" else "SSD"
        if read(dev / "removable") == "1":
            kind = "removable"
        rows.append((dev.name, f"{model or 'Unknown model'} · {size_text(sectors * 512)} · {kind}"))
    return rows


