VERSION = "1.17.4"


SYS = Path("/sys")


PROC = Path("/proc")


HELPER = "/usr/local/libexec/loq-center-helper"


ENVYCONTROL = (shutil.which("envycontrol", path="/usr/bin:/usr/sbin:/bin:/sbin:/usr/local/bin")
               or "/usr/bin/envycontrol")  # the same path the root helper runs


COOLING_STATE = Path("/run/loq-center-cooling.json")


MUX_PENDING = Path("/run/loq-center-mux")  # written by the helper until the next reboot


IGPU_PENDING = Path("/run/loq-center-igpu")  # same, for Integrated / Hybrid in the firmware


CONFIG_DIR = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")


