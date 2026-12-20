# ----------------------------------- system report: memory modules (through the helper)

JEDEC_MAKERS = {"80CE": "Samsung", "80AD": "SK Hynix", "802C": "Micron", "859B": "Crucial",
                "04CD": "G.Skill", "9801": "Kingston"}  # codes that some firmware prints instead of a name


def jedec_name(text):
    """Memory makers that firmware writes as a code get their name, with the code kept."""
    if not text:
        return None
    name = JEDEC_MAKERS.get(text.upper())
    return f"{name} ({text})" if name else text


def module_rows(modules):
    """Rows for the Memory card from the helper's answer."""
    rows = []
    for module in modules:
        if not module.get("size_mb"):
            rows.append((module.get("slot") or "Slot", "Empty"))
            continue
        gb = module["size_mb"] / 1024
        speed = module.get("configured_speed") or module.get("speed")
        parts = [f"{gb:g} GB {module.get('type') or ''} {module.get('form') or ''}".replace("  ", " ").strip(),
                 f"{speed} MT/s" if speed else None, jedec_name(module.get("manufacturer")), module.get("part")]
        rows.append((module.get("slot") or "Slot", " · ".join(p for p in parts if p)))
    return rows


def memory_modules():
    """Asks the root helper for the memory chips' maker, part number and speed (needs the password)."""
    out = helper("read", "memory", timeout=60)
    try:
        modules = json.loads(out)
    except ValueError:
        raise ActionError("The helper gave an unexpected answer.")
    if not isinstance(modules, list) or not modules:
        raise ActionError("The firmware lists no memory modules.")
    return module_rows(modules)


