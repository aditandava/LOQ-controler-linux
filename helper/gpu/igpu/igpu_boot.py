def igpu_boot():
    """Runs at every startup, before the login screen. The firmware remembers iGPU only
    but still shows the NVIDIA card after a reboot, until it is told about it."""
    method = igpu_method()
    if method is None or igpu_state(method) != "integrated":
        return
    if integrated_blocker():
        print("The screen needs NVIDIA, so it was left on.")
        return
    if IGPU_TRYING.exists():
        print("The last removal never finished, so NVIDIA was left on. "
              "Pick Hybrid, then Integrated, to try again.")
        return
    udevadm = find_bin("udevadm")
    if udevadm:
        subprocess.run([udevadm, "settle", "--timeout=15"], capture_output=True,
                       env=CLEAN_ENV, check=False)
    IGPU_TRYING.write_text("removing NVIDIA\n")
    os.sync()  # must survive a forced power off
    try:
        remove_nvidia(method)
    finally:
        IGPU_TRYING.unlink(missing_ok=True)


