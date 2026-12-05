<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:F97316,50:EF4444,100:8B7CF6&height=190&section=header&text=LOQ%20Center&fontSize=56&fontColor=ffffff&fontAlignY=36&animation=fadeIn&desc=Control%20panel%20for%20Lenovo%20LOQ%20and%20Legion%20laptops&descSize=17&descAlignY=58" alt="LOQ Center" width="100%">

<img src="icon/loq-center.svg" alt="LOQ Center icon" width="132" height="132">

[![Typing SVG](https://readme-typing-svg.demolab.com?font=Fira+Code&weight=500&size=20&pause=1400&color=F97316&center=true&vCenter=true&width=560&lines=One+control+panel+for+your+laptop;Simple.+Fast.+Native+to+Linux.;Developed+using+Claude+AI)](https://github.com/aditandava/LOQ-controler-linux)

![Version](https://img.shields.io/badge/version-1.17.4-F97316?style=for-the-badge)
![License](https://img.shields.io/badge/license-GPL--3.0--or--later-3B82F6?style=for-the-badge)
![Python](https://img.shields.io/badge/python-3.10%2B-8B7CF6?style=for-the-badge&logo=python&logoColor=white)
![GTK](https://img.shields.io/badge/GTK-3-1F9E78?style=for-the-badge&logo=gtk&logoColor=white)

[![Stars](https://img.shields.io/github/stars/aditandava/LOQ-controler-linux?style=flat-square&logo=github&color=F97316)](https://github.com/aditandava/LOQ-controler-linux/stargazers)
[![Forks](https://img.shields.io/github/forks/aditandava/LOQ-controler-linux?style=flat-square&logo=github&color=3B82F6)](https://github.com/aditandava/LOQ-controler-linux/network/members)
[![Issues](https://img.shields.io/github/issues/aditandava/LOQ-controler-linux?style=flat-square&color=8B7CF6)](https://github.com/aditandava/LOQ-controler-linux/issues)
[![Last commit](https://img.shields.io/github/last-commit/aditandava/LOQ-controler-linux?style=flat-square&color=1F9E78)](https://github.com/aditandava/LOQ-controler-linux/commits/main)
![Repo size](https://img.shields.io/github/repo-size/aditandava/LOQ-controler-linux?style=flat-square&color=64748B)

<br>

[![Install](https://img.shields.io/badge/-Install-F97316?style=for-the-badge)](#install)
[![Use](https://img.shields.io/badge/-Use-EF4444?style=for-the-badge)](#use)
[![Troubleshooting](https://img.shields.io/badge/-Troubleshooting-8B7CF6?style=for-the-badge)](#troubleshooting)
[![Uninstall](https://img.shields.io/badge/-Uninstall-3B82F6?style=for-the-badge)](#uninstall)
[![Develop](https://img.shields.io/badge/-Develop-1F9E78?style=for-the-badge)](#develop)

</div>

<br>

> [!IMPORTANT]
> LOQ Center changes hardware power limits, fan controls and GPU/firmware modes. Read what the installer asks before you
> grant `sudo`, `pkexec` or Secure Boot permissions.

## Requirements

| | |
|---|---|
| **Laptop** | A Lenovo LOQ or Legion |
| **System** | Arch-based, Debian-based, Fedora or openSUSE (the installer sets up the packages) |
| **Python** | 3.10 or newer, with GTK 3 and pycairo |
| **Packages** | `polkit`, `brightnessctl`, `librsvg` |
| **Kernel module** | `acpi_call`, for full fan speed and dGPU only mode |
| **Optional** | `envycontrol` |

The installer installs missing packages on Arch, Debian, Ubuntu, Fedora and openSUSE, and sets up `acpi_call` on Arch and
Debian/Ubuntu. On Fedora and openSUSE, install `acpi_call` manually. On any other distribution, install `python3`, GTK 3,
`pkexec` and `brightnessctl` yourself.

## Install

<table>
<tr>
<td align="center" width="33%"><b>1 · Clone</b></td>
<td align="center" width="33%"><b>2 · Run the installer</b></td>
<td align="center" width="33%"><b>3 · Open the app</b></td>
</tr>
<tr>
<td align="center">Get the files</td>
<td align="center">Enter your <code>sudo</code> password when asked</td>
<td align="center">Launch <b>LOQ Center</b></td>
</tr>
</table>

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

> [!TIP]
> **To update**, get the new files and run the same script again, then close and reopen LOQ Center. The installed copy only
> changes when you run the installer.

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

<details>
<summary><b>Black screen after switching to or from Integrated</b></summary>

<br>

Press `Ctrl+Alt+F3`, log in, then run:

```bash
sudo /usr/local/libexec/loq-center-helper gpu hybrid && sudo reboot
```

</details>

<details>
<summary><b>Startup hangs in Integrated mode</b></summary>

<br>

Add `systemd.mask=loq-center-igpu.service` to the kernel line in the boot menu, then pick Hybrid.

</details>

<details>
<summary><b>Black screen after dGPU only</b></summary>

<br>

Restart, press `F2`, and set Graphics Device back to the switchable option.

</details>

<details>
<summary><b>Fans do not reach full speed</b></summary>

<br>

Reboot, and check that `acpi_call` loads. Secure Boot can block it.

</details>

<details>
<summary><b>Still the old look after an update</b></summary>

<br>

Run `bash loq_controller_install.sh` again, then close and reopen LOQ Center.

</details>

<details>
<summary><b>Anything else</b></summary>

<br>

Check `~/.cache/loq-center/log` and run `loq-center --status`.

</details>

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

Released under **GPL-3.0-or-later**, © 2026 aditandava. See [LICENSE](LICENSE). This software comes **without any
warranty** (see Sections 15–16 of [LICENSE](LICENSE)).

<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:8B7CF6,50:EF4444,100:F97316&height=110&section=footer" alt="" width="100%">

<sub>Not affiliated with Lenovo</sub>

</div>
