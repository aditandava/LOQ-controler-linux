"""Naming PCI devices."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from case_sysinfo import PCI_IDS, app, put


class PciTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        put(self.tmp, "pci.ids", PCI_IDS.rstrip("\n"))
        patcher = patch.object(app, "PCI_IDS_FILES", (str(Path(self.tmp) / "pci.ids"),))
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_names_come_from_the_list(self):
        names = app.pci_names("10de", "25a0", "17aa", "3a4b")
        self.assertEqual(names["vendor"], "NVIDIA Corporation")
        self.assertEqual(names["device"], "GA107M [GeForce RTX 3050 Ti Mobile]")
        self.assertEqual(names["sub_vendor"], "Lenovo")
        self.assertEqual(names["subsystem"], "LOQ NVIDIA board")
        self.assertEqual(app.pci_names("dead", "beef")["vendor"], None)

    def test_labels_are_short_and_fall_back_to_the_ids(self):
        dev = {"vendor": "10de", "device": "25a0"}
        self.assertEqual(app.pci_label(dev), "NVIDIA GeForce RTX 3050 Ti Mobile")
        self.assertEqual(app.pci_label({"vendor": "1234", "device": "5678"}), "PCI device 1234:5678")
        self.assertEqual(app.short_device("Plain name"), "Plain name")

    def test_a_missing_list_is_not_an_error(self):
        with patch.object(app, "PCI_IDS_FILES", ("/nonexistent/pci.ids",)):
            self.assertIsNone(app.pci_names("10de", "25a0")["vendor"])

    def test_graphics_rows_for_an_intel_plus_nvidia_laptop(self):
        sysdir = tempfile.mkdtemp()
        for slot, ids, extra in (("0000:00:02.0", ("8086", "46a6", "030000"), {}),
                                 ("0000:01:00.0", ("10de", "25a0", "030200"), {"power/runtime_status": "suspended"})):
            base = f"bus/pci/devices/{slot}/"
            put(sysdir, base + "vendor", "0x" + ids[0])
            put(sysdir, base + "device", "0x" + ids[1])
            put(sysdir, base + "class", "0x" + ids[2])
            put(sysdir, base + "subsystem_vendor", "0x17aa")
            put(sysdir, base + "subsystem_device", "0x3a4b")
            for name, text in extra.items():
                put(sysdir, base + name, text)
        with patch.object(app, "SYS", Path(sysdir)):
            rows = dict(app.gpu_rows())
        self.assertEqual(rows["Graphics 1"], "Intel Iris Xe Graphics")
        self.assertEqual(rows["  Video memory 1"], "Shared with system RAM")
        self.assertEqual(rows["Graphics 2"], "NVIDIA GeForce RTX 3050 Ti Mobile")
        self.assertIn("Asleep", rows["  Video memory 2"])  # never woken just to look
        self.assertEqual(rows["  Board 2"], "Lenovo LOQ NVIDIA board")
        self.assertEqual(rows["  Power state 2"], "suspended")


if __name__ == "__main__":
    unittest.main()
