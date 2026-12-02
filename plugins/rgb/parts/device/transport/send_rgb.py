def send_rgb(profile, err_cls=RGBError):
    pkt = build_packet(profile)
    hid_path, _ = find_hidraw()
    if hid_path is not None:
        try:
            _send_hidraw(hid_path, pkt)
            return f"RGB applied ({profile.get('effect', 'Static')})."
        except PermissionError:
            pass
        except OSError as err:
            if not HAS_USB:
                raise err_cls(f"HID write failed: {err}")

    if not HAS_USB:
        raise err_cls("Permissions missing on hidraw and PyUSB is not installed.")
    dev = find_device()
    if dev is None:
        raise err_cls("No ITE RGB keyboard found. Check udev rules and USB connection.")
    try:
        _send_pyusb(dev, pkt)
    except Exception as exc:
        raise err_cls(f"USB error: {exc} (re-run loq_rgb.sh if permission denied)")
    return f"RGB applied ({profile.get('effect', 'Static')})."


