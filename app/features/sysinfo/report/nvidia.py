# -------------------------------------------- system report: NVIDIA memory (on request)

def nvidia_memory():
    """Asks nvidia-smi for the NVIDIA GPU's name, memory and driver. This wakes the GPU."""
    code, out, err = run(["nvidia-smi", "--query-gpu=name,memory.total,driver_version",
                          "--format=csv,noheader,nounits"])
    if code != 0 or not out:
        raise ActionError(err or out or "nvidia-smi failed.")
    rows = []
    for number, line in enumerate(out.splitlines(), 1):
        values = [v.strip() for v in line.split(",")]
        if len(values) != 3:
            raise ActionError("Unexpected nvidia-smi output.")
        name, total, driver = values
        suffix = f" {number}" if number > 1 else ""
        rows += [(f"NVIDIA GPU{suffix}", name), (f"  Video memory (VRAM){suffix}", f"{float(total) / 1024:.1f} GB"),
                 (f"  Driver version{suffix}", driver)]
    return rows


