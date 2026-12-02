def _send_pyusb(dev, pkt):
    reattach = False
    claimed = False
    try:
        try:
            if dev.is_kernel_driver_active(0):
                dev.detach_kernel_driver(0)
                reattach = True
        except (usb.core.USBError, NotImplementedError):
            pass
        usb.util.claim_interface(dev, 0)
        claimed = True
        dev.ctrl_transfer(0x21, 0x09, 0x03CC, 0x0000, pkt, timeout=1000)
    finally:
        if claimed:
            try:
                usb.util.release_interface(dev, 0)
            except Exception:
                pass
        if reattach:
            try:
                dev.attach_kernel_driver(0)
            except Exception:
                pass
        usb.util.dispose_resources(dev)


