def remove_nvidia(method):
    for _ in range(IGPU_TRIES):
        if not nvidia_pci():
            break
        loaded = nvidia_modules()
        if loaded:
            modprobe = find_bin("modprobe")
            if modprobe:
                subprocess.run([modprobe, "-r", *loaded], capture_output=True,
                               env=CLEAN_ENV, check=False)
        if nvidia_in_use():
            print("The NVIDIA driver is in use. Waiting.")  # never remove a card in use
        else:
            for dev in nvidia_pci():
                safe_write(dev / "power/control", "auto")
            gamezone(method, IGPU_NOTIFY, 1)
        time.sleep(5)
    if nvidia_pci():
        raise Fail("NVIDIA is still on. It will be tried again at the next startup.")
    print("NVIDIA is off.")


