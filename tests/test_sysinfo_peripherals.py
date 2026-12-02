"""Screen, keyboard, memory and cache facts."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from case_sysinfo import app, edid, put


class PeripheralTests(unittest.TestCase):
    def test_cache_sizes(self):
        self.assertEqual([app.cache_text(s) for s in ("48K", "1280K", "2048K", "20M", "266240K", "weird")],
                         ["48 KB", "1.25 MB", "2 MB", "20 MB", "260 MB", "weird"])

    def test_screen_from_edid(self):
        info = app.edid_info(edid())
        self.assertEqual((info["maker"], info["name"], info["width"], info["height"]),
                         ("BOE", "NE156QHM-NY3", 2560, 1440))
        self.assertAlmostEqual(info["inches"], 15.4, delta=0.3)
        self.assertIsNone(app.edid_info(b"\0" * 128))
        self.assertIsNone(app.edid_info(b"short"))
        sysdir = tempfile.mkdtemp()
        put(sysdir, "class/drm/card1-eDP-1/status", "connected")
        (Path(sysdir) / "class/drm/card1-eDP-1/edid").write_bytes(edid())
        put(sysdir, "class/drm/card1-HDMI-A-1/status", "disconnected")
        with patch.object(app, "SYS", Path(sysdir)):
            rows = dict(app.display_rows())
        self.assertIn("2560×1440", rows["Built-in screen"])
        self.assertNotIn("HDMI-A-1", rows)

    def test_keyboards(self):
        text = '''I: Bus=0011 Vendor=0001 Product=0001 Version=ab41
N: Name="AT Translated Set 2 keyboard"
H: Handlers=sysrq kbd event3 leds
B: EV=120013

I: Bus=0019 Vendor=0000 Product=0001 Version=0000
N: Name="Power Button"
H: Handlers=kbd event0
B: EV=3

I: Bus=0003 Vendor=17ef Product=6047 Version=0111
N: Name="Lenovo USB Keyboard Consumer Control"
H: Handlers=kbd event8
B: EV=1f
'''
        rows = app.keyboard_rows(text)
        self.assertEqual(rows[0], ("Built-in keyboard", "AT Translated Set 2 keyboard (id 0001:0001)"))
        self.assertEqual(len(rows), 2)  # only the real keyboard, and the honest note
        self.assertIn("Not provided", rows[1][1])
        self.assertEqual(app.keyboard_rows("N: Name=\"Mouse\"\nH: Handlers=mouse0\n"), [])

    def test_memory_totals(self):
        proc = tempfile.mkdtemp()
        put(proc, "meminfo", "MemTotal:       16000000 kB\nSwapTotal:       4000000 kB")
        with patch.object(app, "PROC", Path(proc)):
            rows = dict(app.memory_rows())
        self.assertEqual(rows["RAM usable by the system"], "15.3 GiB")
        self.assertEqual(rows["Swap"], "3.8 GiB")


if __name__ == "__main__":
    unittest.main()
