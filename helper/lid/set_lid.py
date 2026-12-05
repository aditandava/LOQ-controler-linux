def set_lid(source, action):
    """Chooses what closing the lid (source "battery" or "ac") or pressing the power button ("button") does.
    The action is one of LID_ACTIONS."""
    if source not in LID_SOURCES or action not in LID_ACTIONS:
        raise Fail("Unknown lid setting.")
    if action == "hibernate" and not can_hibernate():
        raise Fail("This system cannot hibernate: it needs swap and a resume= boot option.")
    now = lid_read()
    if now is None:
        raise Fail("systemd-logind did not answer, so the lid action cannot be changed.")
    wanted = {**now, source: action}
    old = write_lid_file(wanted)
    try:
        reload_logind()
        applied = wait_for_lid(wanted)
    except Fail:
        restore_lid_file(old)
        raise
    if not applied:
        restore_lid_file(old)
        with contextlib.suppress(Fail):
            reload_logind()
        others = lid_overrides()
        raise Fail("systemd-logind did not take the new lid action."
                   + (f" Another file also sets it: {', '.join(others)}" if others else " Reboot and try again."))
    print(f"{LID_WORDS[source]}: {action}")
