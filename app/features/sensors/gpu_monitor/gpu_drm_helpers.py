# ---------------------------------------------------- GPU inventory and mode

def _drm_card_for_pci(pci_path, sys_root):
    drm_dir = pci_path / "drm"
    if drm_dir.is_dir():
        for item in sorted(drm_dir.glob("card[0-9]*")):
            if "-" not in item.name:
                return item.name
    try:
        target = pci_path.resolve()
    except OSError:
        target = pci_path
    for item in sorted((sys_root / "class/drm").glob("card[0-9]*")):
        if "-" in item.name:
            continue
        try:
            if (item / "device").resolve() == target:
                return item.name
        except OSError:
            continue
    return None


def _panel_on_dgpu_root(sys_root, dgpu):
    if not dgpu:
        return False
    drm = sys_root / "class/drm"
    try:
        dgpu_target = dgpu["path"].resolve()
    except OSError:
        dgpu_target = dgpu["path"]
    for conn in drm.glob("card*-eDP-*"):
        if read(conn / "status") == "connected":
            card = conn.name.split("-")[0]
            if dgpu.get("card") and card == dgpu["card"]:
                return True
            if dgpu.get("vendor") and read(drm / card / "device/vendor") == dgpu["vendor"]:
                try:
                    if (drm / card / "device").resolve() == dgpu_target:
                        return True
                except OSError:
                    if dgpu["vendor"] == "0x10de":
                        return True
    return False
