def stop_hypridle():
    run(["systemctl", "--user", "stop", "hypridle.service"], timeout=4)
    run(["pkill", "-x", "hypridle"], timeout=3)


