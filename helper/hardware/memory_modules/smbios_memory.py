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


