# ---------------------------------------------------------- system information: machine

CHASSIS_TYPES = {"3": "Desktop", "8": "Portable", "9": "Laptop", "10": "Notebook", "11": "Handheld",
                 "14": "Sub-notebook", "30": "Tablet", "31": "Convertible", "32": "Detachable"}


def dmi_rows():
    """The make and model of the machine, from the firmware's DMI table."""
    dmi = SYS / "class/dmi/id"

    def field(name):
        value = read(dmi / name)
        junk = {"", "none", "default string", "to be filled by o.e.m.", "not applicable", "unknown"}
        return None if value is None or value.lower() in junk else value

    rows = [("Manufacturer", field("sys_vendor")),
            ("Model", field("product_version") or field("product_family")),
            ("Model number (machine type)", field("product_name")),
            ("Product family", field("product_family")),
            ("SKU", field("product_sku")),
            ("Type", CHASSIS_TYPES.get(field("chassis_type") or "", None)),
            ("Motherboard", " ".join(p for p in (field("board_vendor"), field("board_name")) if p) or None),
            ("BIOS", " ".join(p for p in (field("bios_vendor"), field("bios_version")) if p) or None),
            ("BIOS date", field("bios_date"))]
    if rows[3][1] == rows[1][1]:  # the same words twice
        rows[3] = ("Product family", None)
    return [(label, value) for label, value in rows if value]


