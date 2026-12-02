def custom_profile_node():
    """The class device that accepts "custom". The legacy ACPI file rejects it since kernel 6.14."""
    dirs = sorted((SYS / "class/platform-profile").glob("platform-profile-*"),
                  key=lambda p: (not any(k in (safe_read(p / "name") or "").lower()
                                         for k in ("lenovo", "ideapad", "legion")), p.name))
    for d in dirs:
        if "custom" in (safe_read(d / "choices") or "").split():
            return d / "profile"
    return None


def lenovo_hwmon_dirs():
    out = []
    for hw in sorted((SYS / "class/hwmon").glob("hwmon*")):
        name = (safe_read(hw / "name") or "").lower()
        if any(k in name for k in ("legion", "lenovo", "ideapad")):
            out.append(hw)
    return out


