# ------------------------------------------------------------------- PCI device names
# The System tab names the GPU, Wi-Fi chip and so on from the pci.ids list that ships with the
# system. Only sysfs and that text file are read: a sleeping NVIDIA GPU is never woken up.

PCI_IDS_FILES = ("/usr/share/hwdata/pci.ids", "/usr/share/misc/pci.ids", "/usr/share/pci.ids")
PCI_SHORT = {"Intel Corporation": "Intel", "NVIDIA Corporation": "NVIDIA",
             "Advanced Micro Devices, Inc. [AMD/ATI]": "AMD", "Advanced Micro Devices, Inc. [AMD]": "AMD",
             "Realtek Semiconductor Co., Ltd.": "Realtek", "MEDIATEK Corp.": "MediaTek"}


