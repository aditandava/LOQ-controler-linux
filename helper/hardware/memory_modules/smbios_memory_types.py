# --------------------------------------------------------------- memory modules (read only)
# The firmware lists each memory slot in an SMBIOS "type 17" record. Only root may read them.

SMBIOS_MEMORY_TYPES = {0x18: "DDR3", 0x1A: "DDR4", 0x1B: "LPDDR", 0x1C: "LPDDR2", 0x1D: "LPDDR3",
                       0x1E: "LPDDR4", 0x22: "DDR5", 0x23: "LPDDR5"}
SMBIOS_FORMS = {0x09: "DIMM", 0x0B: "Row of chips", 0x0D: "SODIMM", 0x0F: "FB-DIMM"}
SMBIOS_EMPTY = {"", "unknown", "not specified", "no dimm", "to be filled by o.e.m.", "none", "undefined"}


