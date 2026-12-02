def _send_hidraw(path, pkt):
    fd = os.open(str(path), os.O_RDWR)
    try:
        fcntl.ioctl(fd, HIDIOCSFEATURE_33, bytearray(pkt))
    finally:
        os.close(fd)


