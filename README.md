<div align="center">

<img src="icon/loq-center.svg" alt="LOQ Center icon" width="140" height="140">

# LOQ Center for Linux

[![Typing SVG](https://readme-typing-svg.demolab.com?font=Fira+Code&weight=500&size=20&pause=1400&color=F97316&center=true&vCenter=true&width=560&lines=One+control+panel+for+Lenovo+LOQ+%2F+Legion;Simple.+Fast.+Native+to+Linux.;Developed+using+Claude+AI)](https://github.com/aditandava/LOQ-controler-linux)

![Version](https://img.shields.io/badge/version-1.17.4-F97316?style=for-the-badge)
![License](https://img.shields.io/badge/license-GPL--3.0--or--later-3B82F6?style=for-the-badge)
![Python](https://img.shields.io/badge/python-3.10%2B-8B7CF6?style=for-the-badge&logo=python&logoColor=white)
![GTK](https://img.shields.io/badge/GTK-3-1F9E78?style=for-the-badge&logo=gtk&logoColor=white)

**[Install](#install) · [Use](#use) · [Troubleshooting](#troubleshooting) · [Uninstall](#uninstall) · [Develop](#develop)**

</div>

---

A control panel for Lenovo LOQ and Legion laptops. It runs on Arch-based, Debian-based, Fedora and openSUSE systems.

## Requirements

- A Lenovo LOQ or Legion laptop
- Python 3.10 or newer with GTK 3 and pycairo
- `polkit`, `brightnessctl`, `librsvg`
- `acpi_call` for full fan speed and dGPU only mode
- Optional: `envycontrol`

The installer installs missing packages on Arch, Debian, Ubuntu, Fedora and openSUSE. On any other distribution, install
`python3`, GTK 3, `pkexec` and `brightnessctl` yourself. It sets up `acpi_call` on Arch and Debian/Ubuntu. On Fedora and
openSUSE, install `acpi_call` manually.

## Install

```bash
git clone https://github.com/aditandava/LOQ-controler-linux loq-center-linux
cd loq-center-linux
bash loq_controller_install.sh
```

Run it as your normal user. The terminal asks for your `sudo` password, and to confirm package installs.

<details>
<summary><b>Secure Boot</b></summary>

<br>

If UEFI Secure Boot is on and the kernel blocks the unsigned `acpi_call` module, the installer asks
`Create a signing key and enrol it now? [y/N]`. Press **`y`**, enter a one-time password when `mokutil` asks, and reboot.
At the blue **MOK Manager** screen choose **Enroll MOK → Continue → Yes → enter your one-time password → Reboot**.

If you pressed `N`, enroll the key later:

```bash
sudo mkdir -p /var/lib/dkms
sudo openssl req -new -x509 -newkey rsa:2048 -nodes -days 36500 \
  -subj "/CN=LOQ Center DKMS MOK/" -outform DER \
  -keyout /var/lib/dkms/mok.key -out /var/lib/dkms/mok.pub
sudo chmod 600 /var/lib/dkms/mok.key
sudo dkms autoinstall
sudo mokutil --import /var/lib/dkms/mok.pub
```

Then reboot and finish **Enroll MOK** as above.

</details>

**Update:** get the new files and run the same script again, then close and reopen LOQ Center.

## Use

Open **LOQ Center** from your app launcher, or run:

```bash
~/.local/bin/loq-center
```

| Option | Result |
|---|---|
| `--status` | Print detected hardware data as JSON |
| `--version` | Print the version |
| `--daemon` | Run the Smart Switch background watcher |

## Troubleshooting

| Problem | Fix |
|---|---|
| Black screen after switching to or from Integrated | Press `Ctrl+Alt+F3`, log in, run `sudo /usr/local/libexec/loq-center-helper gpu hybrid && sudo reboot` |
| Startup hangs in Integrated mode | Add `systemd.mask=loq-center-igpu.service` to the kernel line in the boot menu, then pick Hybrid |
| Black screen after dGPU only | Restart, press `F2`, set Graphics Device back to the switchable option |
| Fans do not reach full speed | Reboot, and check that `acpi_call` loads (Secure Boot can block it) |
| Still the old look after an update | Run `bash loq_controller_install.sh` again, then close and reopen LOQ Center |
| Anything else | Check `~/.cache/loq-center/log` and `loq-center --status` |

## Uninstall

```bash
bash loq_controller_install.sh --uninstall
```

If you added the RGB tab, run `bash loq_rgb.sh --uninstall` **first**. Battery and performance settings stay as you last
set them.

## Develop

```bash
make build      # section files -> src/, loq_controller_install.sh, loq_rgb.sh
make check      # build + syntax + bash -n + tests
make run        # open the GUI from this folder
```

Edit the section files in `app/`, `helper/`, `installer/` and `plugins/rgb/`, never the built files. See
[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the section map and how to add a tab, and
[docs/LOQ Center file guide.md](<docs/LOQ Center file guide.md>) for detailed information.

## License

Released under **GPL-3.0-or-later**, © 2026 aditandava. See [LICENSE](LICENSE).

This software changes hardware power limits, fan controls and GPU/firmware modes on your laptop and comes **without any
warranty** (see Sections 15–16 of [LICENSE](LICENSE)). Always read what the installer asks before you grant `sudo`,
`pkexec` or Secure Boot permissions.

<div align="center">

<sub>Not affiliated with Lenovo</sub>

</div>
