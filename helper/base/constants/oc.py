OC_LIMITS = {"gpc": (-250, 250), "mem": (-500, 500)}  # MHz. Hard limits, whatever the driver would allow


OC_PARTS = {"gpc": "Gpc", "mem": "Mem"}  # axis -> the name used in NVML function names


NVML_ERRORS = {
    2: "the driver refused the value",
    3: "this GPU or driver does not support clock offsets (it needs NVIDIA driver 555 or newer)",
    4: "no permission",
    9: "the NVIDIA driver is not loaded",
    15: "the GPU is not available (is it switched off?)",
}
