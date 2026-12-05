def write_lid_file(values):
    """Writes the drop-in in one step, so logind never sees half a file.
    Returns the old text, or None when the file did not exist."""
    for value in values.values():
        if not re.fullmatch(r"[a-z-]+", value):
            raise Fail(f"Unexpected lid action from systemd-logind: {value!r}")
    old = LID_DROPIN.read_text() if LID_DROPIN.exists() else None
    LID_DROPIN.parent.mkdir(mode=0o755, parents=True, exist_ok=True)
    lines = [f"{LID_SOURCES[source]}={values[source]}" for source in LID_SOURCES]  # all three are pinned
    text = ("# Written by LOQ Center (Power tab). Delete this file to go back to the system default.\n"
            "[Login]\n" + "\n".join(lines) + "\n")
    temp = LID_DROPIN.with_name(LID_DROPIN.name + ".tmp")  # not *.conf, so logind ignores it
    temp.write_text(text)
    os.chmod(temp, 0o644)
    os.replace(temp, LID_DROPIN)
    return old
