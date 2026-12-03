def _gpu_record(dev, sys_root):
    vendor = read(dev / "vendor") or ""
    device = read(dev / "device") or ""
    sub_vendor = read(dev / "subsystem_vendor") or ""
    sub_device = read(dev / "subsystem_device") or ""
    try:
        driver = (dev / "driver").resolve().name
    except OSError:
        driver = None
    return {
        "slot": dev.name,
        "vendor": vendor,
        "device": device,
        "sub_vendor": sub_vendor,
        "sub_device": sub_device,
        "driver": driver,
        "runtime": read(dev / "power/runtime_status") or "active",
        "card": _drm_card_for_pci(dev, sys_root),
        "path": dev,
    }


def _classify_gpus(gpus):
    igpu = dgpu = None
    for gpu in gpus:
        if gpu["vendor"] == "0x10de":
            dgpu = dgpu or gpu
        elif gpu["vendor"] == "0x8086":
            is_integrated = gpu["slot"].endswith("00:02.0") or (
                not (gpu["path"] / "mem_info_vram_total").exists() and igpu is None
            )
            if is_integrated and igpu is None:
                igpu = gpu
            else:
                dgpu = dgpu or gpu
        elif gpu["vendor"] == "0x1002":
            if igpu is None:
                igpu = gpu
            else:
                dgpu = dgpu or gpu
    return igpu, dgpu
