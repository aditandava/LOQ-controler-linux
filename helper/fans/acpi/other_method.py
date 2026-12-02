def other_method():
    return wmi_method(OTHER_GUID)


def acpi_call(command):
    if not ACPI_CALL.exists():
        modprobe = find_bin("modprobe")
        if modprobe:
            subprocess.run([modprobe, "acpi_call"], capture_output=True,
                           env=CLEAN_ENV, check=False)
    if not ACPI_CALL.exists():
        return None
    # /proc/acpi/call holds one reply for everybody: keep each write and read together
    with open(ACPI_LOCK, "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if not safe_write(ACPI_CALL, command):
            return None
        reply = safe_read(ACPI_CALL)
    return reply.strip("\x00\n ") if reply else None


