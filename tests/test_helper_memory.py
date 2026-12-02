"""The root helper reading the memory modules."""
import unittest

from case_sysinfo import helper, memory_record


class HelperMemoryTests(unittest.TestCase):
    def test_reads_a_slot_without_the_serial_number(self):
        slot = helper.smbios_memory(memory_record())
        self.assertEqual(slot, {"slot": "DIMM A", "size_mb": 16384, "form": "SODIMM", "type": "DDR5",
                                "speed": 5600, "configured_speed": 5200, "manufacturer": "Samsung",
                                "part": "M425R2GA3BB0-CWMOD"})
        self.assertNotIn("SERIAL123", repr(slot))

    def test_long_size_empty_slot_and_junk(self):
        self.assertEqual(helper.smbios_memory(memory_record(size=0x7FFF, extended=32768))["size_mb"], 32768)
        empty = helper.smbios_memory(memory_record(size=0, strings=b"DIMM B\0NO DIMM\0Unknown\0Not Specified\0\0"))
        self.assertEqual((empty["size_mb"], empty["manufacturer"], empty["part"]), (0, None, None))
        self.assertEqual(helper.smbios_memory(memory_record(size=0x8000 | 2048))["size_mb"], 2)  # kilobytes
        with self.assertRaises(helper.Fail):
            helper.smbios_memory(b"\x01" * 40)

    def test_the_command_is_read_only_and_known(self):
        self.assertEqual(helper.main(["helper", "read", "nothing"]), 2)


if __name__ == "__main__":
    unittest.main()
