IGPU_TRYING = Path("/var/lib/loq-center-igpu.trying")  # left over if a startup removal hung


IGPU_TRIES = 6  # at startup, five seconds apart


NVIDIA_MODULES = ("nvidia_drm", "nvidia_modeset", "nvidia_uvm", "nvidia")


PROC_MODULES = Path("/proc/modules")


CPUINFO = Path("/proc/cpuinfo")


# Ryzen processors sold without built-in graphics (used in some LOQ 15ARP9)
NO_IGPU_CPUS = re.compile(r"Ryzen (5 7235|7 7435)HS?\b")


NO_IGPU_MESSAGE = ("This processor has no built-in graphics, so the screen stays on the "
                   "graphics card and there is no other mode to switch to.")


OTHER_CARD_MESSAGE = "Mode switching works only with NVIDIA graphics cards."


BIOS_HINT = "You can still change it in the BIOS (F2 at startup, Graphics Device)."


