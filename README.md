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
[![RGB](https://img.shields.io/badge/-RGB%20keyboard-EC4899?style=for-the-badge)](#rgb-keyboard)
[![Wallpaper Sync](https://img.shields.io/badge/-Wallpaper%20Sync-14B8A6?style=for-the-badge)](#wallpaper-sync)
[![Troubleshooting](https://img.shields.io/badge/-Troubleshooting-8B7CF6?style=for-the-badge)](#troubleshooting)
[![Uninstall](https://img.shields.io/badge/-Uninstall-3B82F6?style=for-the-badge)](#uninstall)
[![Develop](https://img.shields.io/badge/-Develop-1F9E78?style=for-the-badge)](#develop)

</div>

<br>

> [!IMPORTANT]
> LOQ Center changes hardware power limits, fan controls and GPU/firmware modes. Read what the installer asks before you
> grant `sudo`, `pkexec` or Secure Boot permissions.

## Features

| Area | What it does |
|---|---|
| **Dashboard** | Live CPU, GPU, memory, battery and fan readings with animated CPU and GPU fans |
| **Power** | Quiet, Balanced, Performance, Max power and Cooling profiles; charge modes; idle and lid actions |
| **Graphics** | Integrated, Hybrid and dGPU only, synced with the firmware (BIOS) graphics mode |
| **Display** | Refresh rate and brightness |
| **System** | Hardware and software report you can copy |
| **Smart Switch** | Applies a profile automatically on charger or battery (the `--daemon` watcher) |
| **RGB keyboard** *(optional)* | 4-zone ITE keyboard lighting with effects, profiles and [Wallpaper Sync](#wallpaper-sync) |

## Requirements

| | |
|---|---|
| **Laptop** | A Lenovo LOQ or Legion |
| **System** | Arch-based, Debian-based, Fedora or openSUSE (the installer sets up the packages) |
| **Python** | 3.10 or newer, with GTK 3 and pycairo |
| **Packages** | `polkit`, `brightnessctl`, `librsvg` |
| **Kernel module** | `acpi_call`, for full fan speed and dGPU only mode |
| **Optional** | `envycontrol`; `python-pyusb` for the RGB tab (installed by `loq_rgb.sh`) |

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

> [!NOTE]
> The RGB keyboard tab is **not** part of this installer. It is a separate, optional step: see
> [RGB keyboard](#rgb-keyboard).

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

## RGB keyboard

The RGB tab is optional and installed by its own script, `loq_rgb.sh`. It controls the 4-zone ITE keyboard found in
LOQ models, and it needs LOQ Center to be installed first.

```bash
cd loq-center-linux
bash loq_controller_install.sh   # 1. the app (skip if already installed)
bash loq_rgb.sh                  # 2. the RGB tab, udev rules and Wallpaper Sync
```

Run it as your normal user, not with `sudo`; it asks for `sudo` itself. The script:

1. installs `python-pyusb` (a fallback USB backend) with your package manager,
2. installs a udev rule so your logged-in user can write to the keyboard without root,
3. installs the plugin as `~/.config/loq-center/plugins/rgb.py`,
4. sets up [Wallpaper Sync](#wallpaper-sync) as a small background service.

Then close and reopen LOQ Center: a **LOQ RGB** tab appears. Re-run `bash loq_rgb.sh` after every update to get the new
plugin version.

| Control | Use |
|---|---|
| **Wallpaper Sync** (Off / Light / Dark) | Keyboard colours follow your wallpaper; see below |
| **Effect, brightness, speed** | Static, Breath, Wave, Spectrum or Off |
| **Keyboard Zones** | A colour for each of the four zones |
| **Profiles** | Saved colour setups to switch between |

While Wallpaper Sync is **Light** or **Dark**, the keyboard is Static in the synced colours and the effect, zone and profile
controls are hidden. Choose **Off** to use them.

To add a keyboard that is not detected, add its USB product ID to `plugins/rgb/70-ite-kbd.rules` and to `ITE_PIDS` in
`plugins/rgb/parts/base/constants/` (see [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)).

## Wallpaper Sync

Wallpaper Sync makes the keyboard lighting and the LOQ Center window follow your desktop wallpaper. It works with
**HyDE** and with **any other wallpaper tool** (Caelestia, swww, hyprpaper, swaybg and others), on any distribution.

### How it works

1. A small background program, `rgb.py --wallpaper-watch`, checks which wallpaper is on the desktop. It looks every two
   seconds by default; without HyDE you can change this in the RGB tab (**Check wallpaper every** 1, 2, 5 or 10 s). A
   shorter time reacts sooner, a longer one uses a little less CPU. With HyDE the setting is hidden, because HyDE
   reports every change at once.
2. When the wallpaper changes, it picks four dominant colours from the picture. A grey picture gives grey lighting.
3. It writes them to `~/.config/loq-center/theme.css`. The LOQ Center window reloads that file at once, so its colours
   follow the wallpaper as well.
4. It sends the colours to the keyboard.

**Light** uses the brighter shade of each colour. **Dark** uses a richer, darker shade, because LEDs show pale colours as
nearly white. **Off** turns Wallpaper Sync off. Choose the mode in the RGB tab.

### Supported wallpaper tools

| Tool | How the wallpaper is found |
|---|---|
| **HyDE** | HyDE's own wallbash template runs the sync, so the colours match your HyDE theme exactly |
| **Caelestia** | `~/.local/state/caelestia/wallpaper/path.txt` |
| **swww** | `swww query` |
| **hyprpaper** | `hyprctl hyprpaper listactive` |
| **swaybg** | the running `swaybg` command line |
| **Anything else** | write the picture path to `~/.config/loq-center/wallpaper_path`, or set `LOQ_WALLPAPER` |

HyDE and the watcher never fight: after a wallpaper change the watcher waits four seconds, and if HyDE has written
`theme.css` in that time it only updates the keyboard from HyDE's colours.

### Starting at login

- **With systemd** (most distributions): `loq_rgb.sh` installs and starts the user service `loq-wallpaper-sync`.
- **Without systemd** (Void, Alpine, Artix and similar): it adds an autostart entry in `~/.config/autostart/`. If your
  compositor does not read autostart entries, add this to your Hyprland config:

  ```
  exec-once = python3 ~/.config/loq-center/plugins/rgb.py --wallpaper-watch
  ```

### Commands

```bash
systemctl --user status loq-wallpaper-sync          # is it running?
journalctl --user -u loq-wallpaper-sync -n 20       # what did it do?
python3 ~/.config/loq-center/plugins/rgb.py --wallpaper-sync              # sync once, from the current wallpaper
python3 ~/.config/loq-center/plugins/rgb.py --wallpaper-sync ~/pic.jpg    # sync once, from a given picture
```

If your wallpaper tool is not detected, run it with a one-line hook that writes the new picture path:

```bash
echo /path/to/picture.jpg > ~/.config/loq-center/wallpaper_path
```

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
<summary><b>The keyboard colours do not change with the wallpaper</b></summary>

<br>

1. In the RGB tab, check that Wallpaper Sync is **Light** or **Dark**, not Off. The log says `Wallpaper sync is off.` when it is Off.
2. Check that the service runs: `systemctl --user status loq-wallpaper-sync`.
3. Read its messages: `journalctl --user -u loq-wallpaper-sync -n 20`. `No wallpaper found` means your tool is not detected;
   use the `wallpaper_path` file described in [Wallpaper Sync](#wallpaper-sync).
4. Try one sync by hand: `python3 ~/.config/loq-center/plugins/rgb.py --wallpaper-sync ~/Pictures/some-picture.jpg`.

</details>

<details>
<summary><b>RGB tab shows "USB error: Access denied" or "Permissions missing"</b></summary>

<br>

Run `bash loq_rgb.sh` again so the udev rule is installed, then log out and in again (or reboot). The rule gives your
logged-in user access to the keyboard.

</details>

<details>
<summary><b>No LOQ RGB tab</b></summary>

<br>

Run `bash loq_rgb.sh` after `loq_controller_install.sh`, then close and reopen LOQ Center. If your keyboard is not an ITE
model from the supported list, the tab cannot find it.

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

If you added the RGB tab, run `bash loq_rgb.sh --uninstall` **first**. It removes the RGB plugin, the udev rule and the
Wallpaper Sync service. Battery and performance settings stay as you last set them.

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
