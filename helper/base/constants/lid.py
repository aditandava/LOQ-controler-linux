LID_DROPIN = Path("/etc/systemd/logind.conf.d/90-loq-center-lid.conf")  # the only file the lid action writes


LID_ACTIONS = ("suspend", "poweroff", "hibernate", "ignore")


LID_SOURCES = {"battery": "HandleLidSwitch", "ac": "HandleLidSwitchExternalPower",
               "button": "HandlePowerKey"}  # source -> logind setting


LID_WORDS = {"battery": "Lid closed on battery", "ac": "Lid closed on the charger", "button": "Power button"}


LOGIND = ("org.freedesktop.login1", "/org/freedesktop/login1", "org.freedesktop.login1.Manager")


LOGIND_DIRS = ("/etc/systemd/logind.conf.d", "/run/systemd/logind.conf.d", "/usr/local/lib/systemd/logind.conf.d",
               "/usr/lib/systemd/logind.conf.d")
