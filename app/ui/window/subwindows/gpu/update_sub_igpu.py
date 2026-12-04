class SubGpuUpdateMixin:
    def update_sub_igpu(self, view, data, history):
        gpus = data.get("gpus") or {}
        self._update_gpu_compute(view, "igpu", gpus.get("igpu"), gpus.get("mode"), history)

    def update_sub_dgpu(self, view, data, history):
        gpus = data.get("gpus") or {}
        self._update_gpu_compute(view, "dgpu", gpus.get("dgpu"), gpus.get("mode"), history)
