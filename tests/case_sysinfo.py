"""The loaded programs and the made-up hardware the System tab tests share."""
import struct
from pathlib import Path

from helpers import load

app = load("src/loq-center", "loq_center_app_sysinfo")
helper = load("src/loq-center-helper", "loq_helper_sysinfo")


PCI_IDS = """# a tiny pci.ids
8086  Intel Corporation
\t46a6  Alder Lake-P GT2 [Iris Xe Graphics]
\t\t17aa 3a4b  LOQ 15IRH8 board
10de  NVIDIA Corporation
\t25a0  GA107M [GeForce RTX 3050 Ti Mobile]
\t\t17aa 3a4b  LOQ NVIDIA board
17aa  Lenovo
C 03  Display controller
"""


def put(root, name, text):
    path = Path(root) / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text + "\n")


def edid(maker=(2, 15, 5), name=b"NE156QHM-NY3\n", width=2560, height=1440, cm=(34, 19)):
    data = bytearray(128)
    data[:8] = bytes([0, 255, 255, 255, 255, 255, 255, 0])
    code = (maker[0] << 10) | (maker[1] << 5) | maker[2]
    data[8], data[9] = code >> 8, code & 255
    data[21], data[22] = cm
    data[54:56] = b"\x01\x01"
    data[56], data[58] = width & 255, (width >> 8) << 4
    data[59], data[61] = height & 255, (height >> 8) << 4
    data[72:77] = bytes([0, 0, 0, 0xFC, 0])
    data[77:77 + len(name)] = name
    return bytes(data)


def memory_record(size=16384, form=0x0D, kind=0x22, speed=5600, configured=5200,
                  strings=b"DIMM A\0Samsung\0SERIAL123\0M425R2GA3BB0-CWMOD\0\0", extended=None):
    raw = bytearray(0x28)
    raw[0], raw[1] = 17, 0x28
    raw[0x0C:0x0E] = struct.pack("<H", size)
    raw[0x0E], raw[0x10], raw[0x12] = form, 1, kind
    raw[0x15:0x17] = struct.pack("<H", speed)
    raw[0x17], raw[0x18], raw[0x1A] = 2, 3, 4
    raw[0x20:0x22] = struct.pack("<H", configured)
    if extended:
        raw[0x1C:0x20] = struct.pack("<I", extended)
    return bytes(raw) + strings
