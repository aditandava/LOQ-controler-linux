LID_LABELS = {
    "suspend": "Sleep", "poweroff": "Power off", "hibernate": "Hibernate", "ignore": "Do nothing",
    "hybrid-sleep": "Hybrid sleep", "suspend-then-hibernate": "Sleep, then hibernate", "sleep": "Sleep (automatic)",
    "lock": "Lock only", "halt": "Halt", "reboot": "Restart", "kexec": "kexec",
}  # every value systemd-logind accepts for a lid action

LID_CHOICES = ("suspend", "poweroff", "hibernate", "ignore")  # the buttons; the helper accepts the same four

LID_WHERE = {"battery": "Lid closed, on battery", "ac": "Lid closed, plugged in", "button": "Power button pressed"}

LID_HELP = {
    "suspend": "Suspend to memory. Wakes when the lid opens.",
    "poweroff": "Shut down completely. Unsaved work is lost.",
    "hibernate": "Save to disk and power off. Needs swap and a resume= boot option.",
    "ignore": "Keep running with the lid closed. Do not carry it in a bag like this.",
}

LID_PROPS = ("HandleLidSwitch", "HandleLidSwitchExternalPower", "HandleLidSwitchDocked",
             "HandlePowerKey")  # battery, charger, external screen, power button

LOGIND_BUS = ("org.freedesktop.login1", "/org/freedesktop/login1", "org.freedesktop.login1.Manager")

LID_SLOW_SECONDS = 30  # how long "can hibernate" and the Hyprland lid rules are remembered
