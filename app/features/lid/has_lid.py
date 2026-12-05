def has_lid():
    """True on a laptop: the kernel lists a lid switch (ACPI button or input device)."""
    if Path("/proc/acpi/button/lid").is_dir():
        return True
    return any(read(name) == "Lid Switch" for name in Path("/sys/class/input").glob("input*/name"))
