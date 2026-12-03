class GpuMonitor:
    """Reads active iGPU, dGPU, and VRAM telemetry without waking a sleeping NVIDIA GPU."""

    def __init__(self):
        self.state = {}
        self.nv_stamp = None
        self.nv_cache = None

    def _read_one(self, gpu, sys_root, with_procs=False, live=False):
        if not gpu:
            return None
        vendor = gpu.get("vendor")
        if vendor == "0x8086":
            return read_intel_gpu(gpu, self.state, sys_root=sys_root)
        if vendor == "0x1002":
            return read_amd_gpu(gpu)
        if vendor == "0x10de":
            runtime = gpu.get("runtime")
            if runtime not in ("active", "unsupported"):
                self.nv_stamp, self.nv_cache = None, None
                return {"state": "off" if runtime == "off" else "sleep",
                        "name": gpu_card_name(gpu), "driver": gpu.get("driver"),
                        "runtime": runtime, "load": None}
            now = time.monotonic()
            need_procs = with_procs and not (self.nv_cache and "processes" in self.nv_cache)
            if live or self.nv_stamp is None or now - self.nv_stamp >= GPU_TEMP_EVERY or need_procs:
                self.nv_cache = read_nvidia_gpu(gpu, with_procs=with_procs)
                self.nv_stamp = now
            return dict(self.nv_cache)
        return None

    def reading(self, detail_keys=None, sys_root=None):
        inv = gpu_inventory(sys_root=sys_root)
        mode = inv["mode"]
        igpu_data = self._read_one(inv["igpu"], sys_root) if mode != "dgpu" and inv["igpu"] else None
        want_dgpu_details = bool(detail_keys and ("dgpu" in detail_keys or "vram" in detail_keys))
        live = inv["on_dgpu"] or want_dgpu_details
        dgpu_data = (self._read_one(inv["dgpu"], sys_root, with_procs=want_dgpu_details, live=live)
                     if mode != "igpu" and inv["dgpu"] else None)
        if mode != "igpu" and dgpu_data is None:
            dgpu_data = {"state": "off", "name": "Discrete GPU", "load": None}
        vram_data = None
        if mode in ("hybrid", "dgpu") and dgpu_data is not None:
            used, total = dgpu_data.get("vram_used"), dgpu_data.get("vram_total")
            free = dgpu_data.get("vram_free")
            if free is None and used is not None and total is not None:
                free = max(0.0, total - used)
            pct = (used / total * 100.0) if (used is not None and total) else None
            vram_data = {
                "state": dgpu_data.get("state", "none"),
                "name": dgpu_data.get("name"),
                "driver": dgpu_data.get("driver"),
                "used": used,
                "free": free,
                "total": total,
                "pct": pct,
                "clk_cur": dgpu_data.get("clk_cur"),
                "clk_max": dgpu_data.get("clk_max"),
                "mem_clk_cur": dgpu_data.get("mem_clk_cur"),
                "mem_clk_min": dgpu_data.get("mem_clk_min"),
                "mem_clk_max": dgpu_data.get("mem_clk_max"),
                "mem_load": dgpu_data.get("mem_load"),
                "runtime": dgpu_data.get("runtime"),
                "processes": dgpu_data.get("processes"),
            }
        return {"mode": mode, "igpu": igpu_data, "dgpu": dgpu_data, "vram": vram_data}
