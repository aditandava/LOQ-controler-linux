def ideapad(name):
    for dev in sorted((SYS / "bus/platform/drivers/ideapad_acpi").glob("VPC2004:*")):
        if (dev / name).exists():
            return dev / name
    return None


def platform_profile_nodes():
    """The Lenovo class device if present, else the legacy ACPI file, else any class device."""
    found = []
    for d in (SYS / "class/platform-profile").glob("platform-profile-*"):
        p, c = d / "profile", d / "choices"
        if p.exists() and c.exists():
            name = (safe_read(d / "name") or "").lower()
            other = not any(k in name for k in ("lenovo", "ideapad", "legion"))
            found.append((other, "custom" not in (safe_read(c) or "").split(), d.name, p, c))
    found.sort()
    if found and not found[0][0]:
        return [(found[0][3], found[0][4])]
    legacy_p = SYS / "firmware/acpi/platform_profile"
    legacy_c = SYS / "firmware/acpi/platform_profile_choices"
    if legacy_p.exists() and legacy_c.exists():
        return [(legacy_p, legacy_c)]
    return [(f[3], f[4]) for f in found]


