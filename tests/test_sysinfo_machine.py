"""Machine, processor and storage facts."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from case_sysinfo import app, put


class MachineTests(unittest.TestCase):
    def test_model_and_model_number(self):
        sysdir = tempfile.mkdtemp()
        for name, text in {"sys_vendor": "LENOVO", "product_name": "82XV", "product_version": "LOQ 15IAX9",
                           "product_family": "LOQ 15IAX9", "product_serial": "SECRET123", "chassis_type": "10",
                           "bios_vendor": "LENOVO", "bios_version": "N0CN20WW", "bios_date": "03/01/2024",
                           "board_vendor": "LENOVO", "board_name": "LNVNB161216"}.items():
            put(sysdir, "class/dmi/id/" + name, text)
        with patch.object(app, "SYS", Path(sysdir)):
            rows = dict(app.dmi_rows())
        self.assertEqual(rows["Manufacturer"], "LENOVO")
        self.assertEqual(rows["Model"], "LOQ 15IAX9")
        self.assertEqual(rows["Model number (machine type)"], "82XV")
        self.assertEqual(rows["Type"], "Notebook")
        self.assertNotIn("Product family", rows)  # same words as the model
        self.assertNotIn("SECRET123", repr(rows))  # serial numbers are never shown

    def test_placeholder_firmware_text_is_dropped(self):
        sysdir = tempfile.mkdtemp()
        put(sysdir, "class/dmi/id/sys_vendor", "To Be Filled By O.E.M.")
        put(sysdir, "class/dmi/id/product_name", "Default string")
        with patch.object(app, "SYS", Path(sysdir)):
            self.assertEqual(app.dmi_rows(), [])

    def test_cpu(self):
        text = "\n\n".join(f"processor\t: {n}\nvendor_id\t: GenuineIntel\nmodel name\t: 13th Gen Intel(R) Core(TM) i5-13450HX\n"
                          f"physical id\t: 0\ncore id\t\t: {n // 2}\n" for n in range(4))
        root = tempfile.mkdtemp()
        put(root, "cpu0/cpufreq/cpuinfo_max_freq", "4600000")
        put(root, "cpu0/cache/index2/level", "2")
        put(root, "cpu0/cache/index2/type", "Unified")
        put(root, "cpu0/cache/index2/size", "1280K")
        put(root, "cpu0/cache/index3/level", "3")
        put(root, "cpu0/cache/index3/type", "Unified")
        put(root, "cpu0/cache/index3/size", "20M")
        rows = dict(app.cpu_rows(text, Path(root)))
        self.assertEqual(rows["Processor"], "13th Gen Intel(R) Core(TM) i5-13450HX")
        self.assertEqual(rows["Cores / threads"], "2 cores, 4 threads")
        self.assertEqual(rows["Top speed"], "4.60 GHz")
        self.assertEqual(rows["Cache"], "L2 1.25 MB, L3 20 MB")

    def test_storage(self):
        sysdir = tempfile.mkdtemp()
        put(sysdir, "block/nvme0n1/size", "1000215216")
        put(sysdir, "block/nvme0n1/device/model", "Samsung SSD 980 512GB")
        put(sysdir, "block/loop0/size", "100")
        put(sysdir, "block/sda/size", "7814037168")
        put(sysdir, "block/sda/device/vendor", "Generic")
        put(sysdir, "block/sda/device/model", "USB Stick")
        put(sysdir, "block/sda/removable", "1")
        with patch.object(app, "SYS", Path(sysdir)):
            rows = dict(app.storage_rows())
        self.assertEqual(rows["nvme0n1"], "Samsung SSD 980 512GB · 512 GB · NVMe SSD")
        self.assertIn("removable", rows["sda"])
        self.assertNotIn("loop0", rows)

    def test_storage_ignores_bus_ids_and_tiny_disks(self):
        sysdir = tempfile.mkdtemp()
        put(sysdir, "block/vda/size", "537000000")
        put(sysdir, "block/vda/device/vendor", "0x1af4")
        put(sysdir, "block/vdb/size", "2000")
        with patch.object(app, "SYS", Path(sysdir)):
            rows = dict(app.storage_rows())
        self.assertEqual(rows, {"vda": "Unknown model · 275 GB · SSD"})


if __name__ == "__main__":
    unittest.main()
