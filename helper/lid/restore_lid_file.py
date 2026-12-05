def restore_lid_file(old):
    """Puts the drop-in back as it was before a change that did not take effect."""
    if old is None:
        LID_DROPIN.unlink(missing_ok=True)
    else:
        LID_DROPIN.write_text(old)
