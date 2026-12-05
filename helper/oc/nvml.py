class Nvml:
    """NVIDIA's NVML library through ctypes, so no extra Python package is needed.
    Use: with Nvml() as gpu: gpu.offset("gpc")  (first NVIDIA GPU)."""

    def __enter__(self):
        try:
            self.lib = ctypes.CDLL("libnvidia-ml.so.1")
        except OSError:
            raise Fail("The NVIDIA driver library (libnvidia-ml.so.1) was not found. Is the NVIDIA driver installed?")
        self.call("nvmlInit_v2")
        self.handle = ctypes.c_void_p()
        try:
            self.call("nvmlDeviceGetHandleByIndex_v2", 0, ctypes.byref(self.handle))
        except Fail:
            self.lib.nvmlShutdown()
            raise
        return self

    def __exit__(self, *_):
        self.lib.nvmlShutdown()

    def call(self, name, *args):
        function = getattr(self.lib, name, None)
        if function is None:
            raise Fail("This NVIDIA driver is too old for clock offsets (it needs version 555 or newer).")
        code = function(*args)
        if code != 0:
            raise Fail(f"NVIDIA driver call {name} failed: {NVML_ERRORS.get(code, f'error {code}')}")

    def offset(self, axis):
        value = ctypes.c_int()
        self.call(f"nvmlDeviceGet{OC_PARTS[axis]}ClkVfOffset", self.handle, ctypes.byref(value))
        return value.value

    def offset_range(self, axis):
        low, high = ctypes.c_int(), ctypes.c_int()
        self.call(f"nvmlDeviceGet{OC_PARTS[axis]}ClkMinMaxVfOffset", self.handle, ctypes.byref(low), ctypes.byref(high))
        return low.value, high.value

    def set_offset(self, axis, value):
        self.call(f"nvmlDeviceSet{OC_PARTS[axis]}ClkVfOffset", self.handle, ctypes.c_int(value))

    def persistence(self):
        state = ctypes.c_uint()
        self.call("nvmlDeviceGetPersistenceMode", self.handle, ctypes.byref(state))
        return state.value == 1

    def set_persistence(self, on):
        self.call("nvmlDeviceSetPersistenceMode", self.handle, ctypes.c_uint(1 if on else 0))
