# --------------------------------------------------------------- memory modules (read only)
# The firmware lists each memory slot in an SMBIOS "type 17" record. Only root may read them.

SMBIOS_MEMORY_TYPES = {0x18: "DDR3", 0x1A: "DDR4", 0x1B: "LPDDR", 0x1C: "LPDDR2", 0x1D: "LPDDR3",
                       0x1E: "LPDDR4", 0x22: "DDR5", 0x23: "LPDDR5"}
SMBIOS_FORMS = {0x09: "DIMM", 0x0B: "Row of chips", 0x0D: "SODIMM", 0x0F: "FB-DIMM"}
SMBIOS_EMPTY = {"", "unknown", "not specified", "no dimm", "to be filled by o.e.m.", "none", "undefined"}


def smbios_memory(raw):
    """Maker, size, type and speed of one memory slot from a type 17 record. Serial numbers are left out."""
    if len(raw) < 0x1B or raw[0] != 17:
        raise Fail("Not a memory device record.")
    length = raw[1]
    strings = raw[length:].split(b"\0")

    def text(index):
        if index == 0 or index > len(strings) - 1:
            return None
        value = strings[index - 1].decode("ascii", "replace").strip()
        return None if value.lower() in SMBIOS_EMPTY else value

    word = lambda at: int.from_bytes(raw[at:at + 2], "little") if at + 2 <= length else 0
    size = word(0x0C)
    if size == 0x7FFF and length >= 0x20:
        size = int.from_bytes(raw[0x1C:0x20], "little") & 0x7FFFFFFF  # the long form, in megabytes
    elif size in (0, 0xFFFF):
        size = 0
    elif size & 0x8000:
        size = (size & 0x7FFF) // 1024  # kilobytes
    return {"slot": text(raw[0x10]), "size_mb": size,
            "form": SMBIOS_FORMS.get(raw[0x0E]), "type": SMBIOS_MEMORY_TYPES.get(raw[0x12]),
            "speed": word(0x15) or None, "configured_speed": word(0x20) or None,
            "manufacturer": text(raw[0x17]), "part": text(raw[0x1A])}


def read_memory():
    """Prints the memory slots as JSON."""
    base = Path("/sys/firmware/dmi/entries")
    records = sorted(base.glob("17-*"), key=lambda p: int(p.name.split("-")[1]))
    if not records:
        raise Fail("The firmware does not list memory modules.")
    print(json.dumps([smbios_memory((p / "raw").read_bytes()) for p in records]))
