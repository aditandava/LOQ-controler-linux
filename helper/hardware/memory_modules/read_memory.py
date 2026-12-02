def read_memory():
    """Prints the memory slots as JSON."""
    base = Path("/sys/firmware/dmi/entries")
    records = sorted(base.glob("17-*"), key=lambda p: int(p.name.split("-")[1]))
    if not records:
        raise Fail("The firmware does not list memory modules.")
    print(json.dumps([smbios_memory((p / "raw").read_bytes()) for p in records]))


