MUX_PENDING = Path("/run/loq-center-mux")  # emptied by every reboot


GAMEZONE_GUID = "887B54E3-DDDC-4B2C-8B88-68A26A8835D0"


MUX_SUPPORTED, MUX_GET, MUX_SET = 0x28, 0x29, 0x2A  # GameZone "GSync" methods


MUX_MODES = {"hybrid": 0, "dgpu": 1}


MUX_LABELS = {"hybrid": "Hybrid", "dgpu": "dGPU only"}


# GameZone "iGPU mode" methods: the firmware can take NVIDIA off the system
IGPU_SUPPORT, IGPU_GET, IGPU_SET, IGPU_NOTIFY = 0x3F, 0x40, 0x41, 0x42


IGPU_MODES = {"hybrid": 0, "integrated": 1, "auto": 2}


IGPU_PENDING = Path("/run/loq-center-igpu")  # emptied by every reboot


IGPU_SERVICE = Path("/etc/systemd/system/loq-center-igpu.service")


