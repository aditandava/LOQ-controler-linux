# ------------------------------------------------------------------ system information
# Each function returns rows of (label, value) for one card of the System tab. Nothing here
# needs root, and nothing wakes a sleeping GPU. Serial numbers and IDs are left out on purpose.
# One file per card; the helpers they share are here.


def gib(kib):
    return f"{kib / 1024 / 1024:.1f} GiB"


def size_text(num_bytes):
    """Disk sizes the way they are sold: 512 GB, 1.0 TB."""
    if num_bytes >= 10 ** 12:
        return f"{num_bytes / 10 ** 12:.1f} TB"
    return f"{round(num_bytes / 10 ** 9)} GB"


def cache_text(size):
    """'1280K' becomes '1.25 MB' and '20M' stays '20 MB'; the kernel's units are K and M."""
    number, unit = size[:-1], size[-1:]
    try:
        value = float(number)
    except ValueError:
        return size
    if unit == "K" and value >= 1024:
        value, unit = value / 1024, "M"
    return f"{value:g} {unit}B" if unit in "KM" else size


