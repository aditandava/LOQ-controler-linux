SYS = Path("/sys")


COOLING_STATE = Path("/run/loq-center-cooling.json")


CLEAN_ENV = {"PATH": "/usr/bin:/usr/sbin:/bin:/sbin", "LANG": "C.UTF-8"}


ENVYCONTROL = shutil.which("envycontrol", path=CLEAN_ENV["PATH"] + ":/usr/local/bin") or "/usr/bin/envycontrol"


CHARGE_MODES = ("Standard", "Long_Life", "Fast")


TOGGLES = ("fn_lock", "camera_power")


GPU_MODES = {"integrated": [], "hybrid": ["--rtd3", "2"]}


CMDLINE = Path("/proc/cmdline")


HELPER_LOCK = Path("/run/loq-center-helper.lock")  # one change at a time


HEAVY_PROFILES = ("cooling", "max-power", "ultra-saver")  # only reachable through the "power" action


