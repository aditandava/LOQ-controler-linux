def gpu_stats():
    """Asks nvidia-smi. This wakes the GPU, so it only runs when the user asks."""
    fields = "temperature.gpu,power.draw,utilization.gpu,memory.used,memory.total"
    code, out, err = run(["nvidia-smi", f"--query-gpu={fields}", "--format=csv,noheader,nounits"])
    if code != 0 or not out:
        raise ActionError(err or out or "nvidia-smi failed.")
    values = [v.strip() for v in out.splitlines()[0].split(",")]
    if len(values) != 5:
        raise ActionError("Unexpected nvidia-smi output.")
    temp, watts, use, used, total = values
    return f"{temp} °C   {watts} W   {use}% load   {used} / {total} MiB"


