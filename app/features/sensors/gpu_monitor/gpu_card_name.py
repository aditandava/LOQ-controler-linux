def gpu_card_name(gpu):
    """Human-readable GPU name using pci.ids without waking a sleeping device."""
    if not gpu:
        return "GPU"
    vendor = (gpu.get("vendor") or "").removeprefix("0x").lower()
    device = (gpu.get("device") or "").removeprefix("0x").lower()
    sub_v = (gpu.get("sub_vendor") or "").removeprefix("0x").lower()
    sub_d = (gpu.get("sub_device") or "").removeprefix("0x").lower()
    names = pci_names(vendor, device, sub_v, sub_d) if vendor and device else {}
    label = short_device(names.get("device")) if names.get("device") else None
    if label:
        return label
    return {"0x8086": "Intel Integrated Graphics",
            "0x1002": "AMD Radeon Graphics",
            "0x10de": "NVIDIA GeForce GPU"}.get(gpu.get("vendor"), "Graphics Adapter")
