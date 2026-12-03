def gpu_inventory(sys_root=None):
    """Detects GPUs and active graphics mode ('igpu', 'hybrid', 'dgpu') from sysfs only."""
    root = SYS if sys_root is None else sys_root
    devs = []
    for dev in sorted((root / "bus/pci/devices").glob("*")):
        if (read(dev / "class") or "").startswith("0x03"):
            devs.append(_gpu_record(dev, root))
    igpu, dgpu = _classify_gpus(devs)
    on_dgpu = _panel_on_dgpu_root(root, dgpu)
    on_nvidia = bool(on_dgpu and dgpu and dgpu.get("vendor") == "0x10de")
    if igpu and dgpu:
        mode = "dgpu" if on_dgpu else "hybrid"
    elif dgpu:
        mode = "dgpu"
    else:
        mode = "igpu"
    return {"mode": mode, "igpu": igpu, "dgpu": dgpu, "on_nvidia": on_nvidia, "on_dgpu": on_dgpu}
