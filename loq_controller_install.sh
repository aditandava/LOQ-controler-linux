#!/usr/bin/env bash
# LOQ Center installer for EndeavourOS / Arch with Hyprland and HyDE.
# Install:   bash loq_controller_install.sh
# Remove:    bash loq_controller_install.sh --uninstall
set -euo pipefail

CONFIG="${XDG_CONFIG_HOME:-$HOME/.config}"
DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
BIN="$HOME/.local/bin"
HELPER=/usr/local/libexec/loq-center-helper
POLICY=/usr/share/polkit-1/actions/dev.loqcenter.policy
LID_DROPIN=/etc/systemd/logind.conf.d/90-loq-center-lid.conf
IGPU_SERVICE=/etc/systemd/system/loq-center-igpu.service
DCOL="$CONFIG/hyde/wallbash/always/loq-center.dcol"
DESKTOP="$DATA/applications/loq-center.desktop"
# Where the project files are downloaded from (a fork can set LOQ_REPO_RAW to its own address).
REPO_RAW="${LOQ_REPO_RAW:-https://github.com/aditandava/LOQ-controler-linux/raw}"
# App icon: downloaded from the icon folder of the project.
# To use a different file, run:  LOQ_ICON_URL=https://example.com/my-icon.svg bash loq_controller_install.sh
ICON_FILE="loq-center.svg"
ICON_BASE="$REPO_RAW"
ICON="$DATA/icons/hicolor/scalable/apps/$ICON_FILE"
LUA_MAIN="$CONFIG/hypr/hyprland.lua"
LUA_OWN="$CONFIG/hypr/loq-center.lua"
CONF="$CONFIG/hypr/userprefs.conf"
BEGIN="-- >>> loq-center >>>"
END="-- <<< loq-center <<<"

say() { printf '\033[1;35m::\033[0m %s\n' "$*"; }
die() { printf '\033[1;31mERROR:\033[0m %s\n' "$*" >&2; exit 1; }

[ "$(id -u)" -ne 0 ] || die "Run as your normal user, without sudo."

# Folder of this script when it is a real file (a clone of the project). Empty when it was
# started with: bash <(curl ...)
SELF_DIR=""
SELF="${BASH_SOURCE[0]:-$0}"
if [ -f "$SELF" ] && [ "${SELF#/dev/}" = "$SELF" ] && [ "${SELF#/proc/}" = "$SELF" ]; then
  SELF_DIR="$(cd "$(dirname "$SELF")" && pwd)"
fi

fetch() {  # fetch <url> <destination>
  if command -v curl >/dev/null; then
    curl -fsL --connect-timeout 10 --max-time 60 -o "$2" "$1"
  elif command -v wget >/dev/null; then
    wget -q -T 60 -O "$2" "$1"
  else
    return 1
  fi
}

# get_source <path in the project> <destination>: the copy next to this script, else from GitHub.
get_source() {
  local rel="$1" dest="$2" branch
  if [ -n "$SELF_DIR" ] && [ -f "$SELF_DIR/$rel" ]; then
    cp "$SELF_DIR/$rel" "$dest"
    return 0
  fi
  for branch in main master; do
    if fetch "$REPO_RAW/$branch/$rel" "$dest" && [ -s "$dest" ]; then
      return 0
    fi
  done
  return 1
}

# Only an icon cache that already exists needs a refresh; without one, GTK reads the folder directly.
refresh_icons() {
  if [ -f "$DATA/icons/hicolor/icon-theme.cache" ] && command -v gtk-update-icon-cache >/dev/null; then
    gtk-update-icon-cache -qft "$DATA/icons/hicolor" >/dev/null 2>&1 || true
  fi
}

reload_hypr() {
  if command -v hyprctl >/dev/null && [ -n "${HYPRLAND_INSTANCE_SIGNATURE:-}" ]; then
    hyprctl reload >/dev/null 2>&1 || true
  fi
}

remove_hooks() {
  if [ -f "$LUA_MAIN" ] && grep -qF -- "$BEGIN" "$LUA_MAIN" && grep -qF -- "$END" "$LUA_MAIN"; then
    sed -i --follow-symlinks "/^$BEGIN\$/,/^$END\$/d" "$LUA_MAIN"
  fi
  if [ -f "$CONF" ]; then
    sed -i --follow-symlinks '/# loq-center$/d' "$CONF"
  fi
  rm -f "$LUA_OWN"
}

if [ "${1:-}" = "--uninstall" ]; then
  say "Removing LOQ Center"
  pkill -u "$(id -u)" -f 'loq-center --daemon' >/dev/null 2>&1 || true
  remove_hooks
  rm -f "$BIN/loq-center" "$DESKTOP" "$DCOL" "$CONFIG/loq-center/theme.css" "$ICON"
  refresh_icons
  rmdir "$CONFIG/loq-center/plugins" 2>/dev/null || true
  rmdir "$CONFIG/loq-center" 2>/dev/null || true
  # Leave the firmware in Hybrid: nothing else here could turn NVIDIA back on later
  if [ -x "$HELPER" ] && [ "$(sudo "$HELPER" watch igpu 2>/dev/null || true)" = integrated ]; then
    sudo "$HELPER" gpu hybrid || say "NVIDIA is still set to Integrated in the firmware."
  fi
  if [ -f "$IGPU_SERVICE" ]; then
    sudo systemctl disable loq-center-igpu.service >/dev/null 2>&1 || true
  fi
  if [ -f "$LID_DROPIN" ]; then  # the lid goes back to the system's own action
    sudo rm -f "$LID_DROPIN"
    sudo systemctl kill -s HUP systemd-logind >/dev/null 2>&1 || true
  fi
  sudo rm -f "$HELPER" "$POLICY" "$IGPU_SERVICE" /var/lib/loq-center-igpu.trying
  sudo systemctl daemon-reload >/dev/null 2>&1 || true
  reload_hypr
  say "Removed. Battery and performance settings stay as you last set them; the lid action is back to the system default."
  exit 0
fi
[ -z "${1:-}" ] || die "Unknown option: $1"

deps_pacman() {
  local missing=()
  for pkg in python python-gobject python-cairo gtk3 polkit brightnessctl librsvg; do
    pacman -Q "$pkg" >/dev/null 2>&1 || missing+=("$pkg")
  done
  if [ "${#missing[@]}" -gt 0 ]; then
    say "Installing: ${missing[*]}"
    sudo pacman -S --needed "${missing[@]}" || die "Package install failed. Run 'sudo pacman -Syu', then try again."
  fi
}

deps_apt() {
  local need=()
  command -v python3 >/dev/null || need+=(python3)
  python3 -c 'import gi; gi.require_version("Gtk","3.0"); from gi.repository import Gtk' >/dev/null 2>&1 \
    || need+=(python3-gi gir1.2-gtk-3.0)
  python3 -c 'import cairo, gi._gi_cairo' >/dev/null 2>&1 || need+=(python3-cairo python3-gi-cairo)
  if ! command -v pkexec >/dev/null; then
    if apt-cache show pkexec >/dev/null 2>&1; then
      need+=(pkexec)
    elif apt-cache show policykit-1 >/dev/null 2>&1; then
      need+=(policykit-1)
    elif [ -r /etc/os-release ] && grep -qE '^VERSION_ID="(18|20|22)\.|^VERSION_ID="(10|11)"' /etc/os-release; then
      need+=(policykit-1)
    else
      need+=(pkexec)
    fi
  fi
  dpkg -s librsvg2-common >/dev/null 2>&1 || need+=(librsvg2-common)
  command -v brightnessctl >/dev/null || need+=(brightnessctl)
  if [ "${#need[@]}" -gt 0 ]; then
    say "Installing: ${need[*]}"
    sudo apt-get update && sudo apt-get install -y "${need[@]}" || die "apt-get install failed."
  fi
}

deps_dnf() {
  local need=()
  command -v python3 >/dev/null || need+=(python3)
  python3 -c 'import gi; gi.require_version("Gtk","3.0"); from gi.repository import Gtk' >/dev/null 2>&1 \
    || need+=(python3-gobject gtk3)
  python3 -c 'import cairo, gi._gi_cairo' >/dev/null 2>&1 || need+=(python3-cairo)
  command -v pkexec >/dev/null || need+=(polkit)
  command -v brightnessctl >/dev/null || need+=(brightnessctl)
  if [ "${#need[@]}" -gt 0 ]; then
    say "Installing: ${need[*]}"
    sudo dnf install -y "${need[@]}" || die "dnf install failed."
  fi
}

deps_zypper() {
  local need=()
  command -v python3 >/dev/null || need+=(python3)
  python3 -c 'import gi; gi.require_version("Gtk","3.0"); from gi.repository import Gtk' >/dev/null 2>&1 \
    || need+=(python3-gobject-Gdk typelib-1_0-Gtk-3_0)
  python3 -c 'import cairo, gi._gi_cairo' >/dev/null 2>&1 || need+=(python3-cairo python3-gobject-cairo)
  command -v pkexec >/dev/null || need+=(polkit)
  command -v brightnessctl >/dev/null || need+=(brightnessctl)
  if [ "${#need[@]}" -gt 0 ]; then
    say "Installing: ${need[*]}"
    sudo zypper install -y "${need[@]}" || die "zypper install failed."
  fi
}

deps_other() {
  command -v python3 >/dev/null || die "python3 is required."
  command -v pkexec >/dev/null || die "polkit (pkexec) is required."
}

check_python_version() {
  local py=/usr/bin/python3
  [ -x "$py" ] || py="$(command -v python3 || true)"
  [ -n "$py" ] || die "python3 is required."
  "$py" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' \
    || die "Python 3.10 or newer is required (found $("$py" -V 2>&1))."
}

install_deps() {
  if command -v pacman >/dev/null; then deps_pacman
  elif command -v apt-get >/dev/null; then deps_apt
  elif command -v dnf >/dev/null; then deps_dnf
  elif command -v zypper >/dev/null; then deps_zypper
  else deps_other
  fi
  check_python_version
}

install_deps

# Fan full speed on many LOQ models goes through the acpi_call kernel module.
install_fan_module() {
  modinfo acpi_call >/dev/null 2>&1 && return 0
  if command -v pacman >/dev/null; then
    local pkgs=(acpi_call-dkms) base
    for base in /usr/lib/modules/*/pkgbase; do
      [ -r "$base" ] && pkgs+=("$(cat "$base")-headers")
    done
    say "Installing ${pkgs[*]} (needed for fan full speed and dGPU only)"
    sudo pacman -S --needed "${pkgs[@]}" \
      || say "acpi_call was not installed. Cooling may not reach full fan speed."
  elif command -v apt-get >/dev/null; then
    say "Installing acpi-call-dkms (needed for fan full speed and dGPU only)"
    sudo apt-get install -y acpi-call-dkms "linux-headers-$(uname -r)" \
      || say "acpi_call was not installed. Cooling may not reach full fan speed."
  else
    say "acpi_call is not installed. Install it from your distribution for fan speed and dGPU only."
  fi
}

# True when UEFI Secure Boot is on (read straight from the firmware variable).
secure_boot_on() {
  local var=/sys/firmware/efi/efivars/SecureBoot-8be4df61-93ca-11d2-aa0d-00e098032b8c
  [ -r "$var" ] && [ "$(od -An -t u1 -j4 -N1 "$var" 2>/dev/null | tr -d ' ')" = "1" ]
}

# Secure Boot refuses unsigned modules, and a DKMS-built acpi_call is unsigned.
# This creates a signing key, enrols it (needs one reboot) and rebuilds the module.
setup_secure_boot_signing() {
  local key=/var/lib/dkms/mok.key pub=/var/lib/dkms/mok.pub
  say "Secure Boot is on, so the acpi_call module must be signed to load."
  if [ ! -t 0 ]; then
    say "Not an interactive terminal. Run this script again from a terminal to set up signing."
    return 0
  fi
  local answer
  read -r -p "Create a signing key and enrol it now? [y/N] " answer || answer=""
  case "$answer" in [yY]*) ;; *) say "Skipped. See the README for the manual steps."; return 0 ;; esac

  command -v openssl >/dev/null || { say "openssl is missing, so no key was created."; return 0; }
  if ! command -v mokutil >/dev/null; then
    if   command -v pacman  >/dev/null; then sudo pacman -S --needed mokutil
    elif command -v apt-get >/dev/null; then sudo apt-get install -y mokutil
    elif command -v dnf     >/dev/null; then sudo dnf install -y mokutil
    elif command -v zypper  >/dev/null; then sudo zypper install -y mokutil
    fi || true
  fi
  command -v mokutil >/dev/null || { say "mokutil is missing, so the key could not be enrolled."; return 0; }

  if ! sudo test -f "$key" || ! sudo test -f "$pub"; then
    say "Creating a signing key in /var/lib/dkms"
    sudo mkdir -p /var/lib/dkms
    sudo openssl req -new -x509 -newkey rsa:2048 -nodes -days 36500 \
      -subj "/CN=LOQ Center DKMS MOK/" -outform DER -keyout "$key" -out "$pub" >/dev/null 2>&1 \
      || { say "Could not create the key."; return 0; }
    sudo chmod 600 "$key"
  fi

  # Rebuild so the module is signed with the key (needs DKMS 3 or newer to sign by itself).
  sudo dkms autoinstall >/dev/null 2>&1 || say "dkms could not rebuild the module."

  if sudo mokutil --test-key "$pub" >/dev/null 2>&1; then
    say "The key is already enrolled."
    sudo modprobe acpi_call 2>/dev/null && say "acpi_call loaded." \
      || say "acpi_call still did not load. Check: dmesg | tail"
    return 0
  fi

  say "Set a one-time password. You will type it again at the blue screen after the reboot."
  if sudo mokutil --import "$pub"; then
    say "Next: reboot, choose 'Enroll MOK' -> Continue -> Yes -> enter the password -> Reboot."
    say "After that acpi_call loads and fan speed and GPU switching work."
  else
    say "The key was not queued for enrolment."
  fi
}

install_fan_module
if ! sudo modprobe acpi_call 2>/dev/null; then
  if secure_boot_on; then
    setup_secure_boot_signing
  else
    say "acpi_call did not load (reboot, or check that the module is installed)."
  fi
fi
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

# Run from a copy of the project: build everything again, so an old src folder is never installed.
# The build happens in a throwaway copy, because it rewrites this script while it is running.
if [ -n "$SELF_DIR" ] && [ -f "$SELF_DIR/tools/build.py" ]; then
  say "Deleting old build files and building again"
  fresh="$work/project"
  mkdir -p "$fresh"
  cp -a "$SELF_DIR/." "$fresh/"
  rm -rf "$fresh/src" "$fresh/loq_controller_install.sh" "$fresh/loq_rgb.sh" "$fresh/plugins/rgb/rgb.py"
  find "$fresh" -name __pycache__ -type d -prune -exec rm -rf {} +
  PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 "$fresh/tools/build.py" >/dev/null \
    || die "Build failed, so nothing was installed. Fix the error above."
  SELF_DIR="$fresh"
fi

# The program files live in the src folder of the project. Use them from next to this script
# when it was cloned, otherwise download them.
for part in loq-center loq-center-helper dev.loqcenter.policy loq-center.dcol; do
  get_source "src/$part" "$work/$part" \
    || die "Could not get src/$part. Check your internet connection and that the file is in the src folder of the GitHub project."
done

say "Checking the files"
/usr/bin/python3 -I -c 'import sys
for f in sys.argv[1:]: compile(open(f, encoding="utf-8").read(), f, "exec")' \
  "$work/loq-center" "$work/loq-center-helper" || die "A file is damaged. Download the installer again."
/usr/bin/python3 -c 'import gi; gi.require_version("Gtk", "3.0"); from gi.repository import Gtk' \
  >/dev/null 2>&1 || die "Python GTK3 does not load. Install python-gobject/gtk3 (or python3-gi) and try again."

say "Installing the app (sudo is needed for the root helper)"
sudo install -Dm755 -o root -g root "$work/loq-center-helper" "$HELPER"
sudo install -Dm644 -o root -g root "$work/dev.loqcenter.policy" "$POLICY"
pkill -u "$(id -u)" -f 'loq-center --daemon' >/dev/null 2>&1 || true  # so the new version runs
pkill -u "$(id -u)" -f "$BIN/loq-center( |\$)" >/dev/null 2>&1 || true  # close an open window too
install -Dm755 "$work/loq-center" "$BIN/loq-center"


# Integrated mode: at every startup, switch NVIDIA off again if the firmware is set to iGPU only.
if command -v systemctl >/dev/null; then
  cat > "$work/loq-center-igpu.service" <<UNIT
[Unit]
Description=LOQ Center: keep NVIDIA off in firmware iGPU only mode
After=systemd-modules-load.service systemd-udev-trigger.service
Before=display-manager.service nvidia-persistenced.service nvidia-powerd.service

[Service]
Type=oneshot
ExecStart=$HELPER gpu boot
TimeoutStartSec=90

[Install]
WantedBy=multi-user.target
UNIT
  sudo install -Dm644 -o root -g root "$work/loq-center-igpu.service" "$IGPU_SERVICE"
  { sudo systemctl daemon-reload && sudo systemctl enable loq-center-igpu.service >/dev/null 2>&1; } \
    || say "The startup step was not enabled, so Integrated will not stay after a reboot."
fi
# Download the icon. If GitHub cannot be reached the app still works with a stock icon.
icon_ref="computer-laptop"
install_icon() {
  local tmp="$work/$ICON_FILE" url got=0 urls=()
  if [ -n "${LOQ_ICON_URL:-}" ]; then
    urls=("$LOQ_ICON_URL")
  else
    urls=("$ICON_BASE/main/icon/$ICON_FILE" "$ICON_BASE/master/icon/$ICON_FILE")
  fi
  for url in "${urls[@]}"; do
    if fetch "$url" "$tmp" && [ -s "$tmp" ] && grep -q '<svg' "$tmp"; then
      got=1
      break
    fi
  done
  if [ "$got" -eq 1 ]; then
    install -Dm644 "$tmp" "$ICON"
    refresh_icons
    icon_ref="loq-center"
    say "Icon installed"
  elif [ -f "$ICON" ]; then
    icon_ref="loq-center"
    say "Could not download the icon, so the one already installed was kept."
  else
    say "Could not download the icon from GitHub, so a stock icon is used. Run the installer again once the icon is uploaded."
  fi
}
install_icon

mkdir -p "$(dirname "$DESKTOP")" "$CONFIG/loq-center"
cat > "$DESKTOP" <<DESKTOP_EOF
[Desktop Entry]
Type=Application
Name=LOQ Center
Comment=Battery, performance, display and GPU controls
Exec="$BIN/loq-center"
Icon=$icon_ref
Terminal=false
Categories=Settings;HardwareSettings;
StartupWMClass=loq-center
DESKTOP_EOF

if [ -d "$CONFIG/hyde" ]; then
  say "Adding the HyDE wallbash theme"
  install -Dm644 "$work/loq-center.dcol" "$DCOL"
  if command -v hyde-shell >/dev/null; then
    hyde-shell reload >/dev/null 2>&1 || say "Change your wallpaper once to apply the colours."
  else
    say "Change your wallpaper once to apply the colours."
  fi
else
  say "HyDE config folder not found; the built-in colours will be used."
fi

key_taken() {
  command -v hyprctl >/dev/null || return 1
  hyprctl -j binds 2>/dev/null | /usr/bin/python3 -I -c 'import json, sys
try: binds = json.load(sys.stdin)
except ValueError: sys.exit(1)
hit = any(b.get("modmask") == 65 and str(b.get("key", "")).upper() == "L"
          and "LOQ Center" not in str(b.get("description", ""))
          and "loq-center" not in str(b.get("arg", "")) for b in binds)
sys.exit(0 if hit else 1)'
}

# Hyprland's window rule syntax changed in 0.53: older versions use windowrulev2, newer ones
# "windowrule = float on, match:class ...". Prints the minor number (0.53.1 -> 53), or nothing.
hypr_minor() {
  { hyprctl version 2>/dev/null || Hyprland --version 2>/dev/null || true; } \
    | grep -oE '[0-9]+\.[0-9]+\.[0-9]+' | head -n 1 | cut -d. -f2 || true  # no Hyprland: print nothing
}

remove_hooks
bind_key=1
if key_taken; then
  bind_key=0
  say "SUPER+SHIFT+L is already in use, so no shortcut was added."
fi

if [ -f "$LUA_MAIN" ] && [ -f "$DATA/hypr/hyde.lua" ]; then
  if grep -qE '^return([^A-Za-z0-9_]|$)' "$LUA_MAIN"; then
    say "hyprland.lua ends with 'return', so it was not edited. Open LOQ Center from the app launcher."
  else
    cp "$LUA_MAIN" "$LUA_MAIN.before-loq-center"
    {
      if [ "$bind_key" -eq 1 ]; then
        echo 'hl.bind("SUPER + SHIFT + L", hl.dsp.exec_cmd(os.getenv("HOME") .. "/.local/bin/loq-center"), { description = "[Utilities] LOQ Center" })'
      fi
      echo 'hl.window_rule({ name = "loq-center", match = { class = "^(loq-center|dev[.]loqcenter[.]App)$" }, float = true, center = true })'
      # Starts the plug-in / unplug watcher at login. Wrapped so a Hyprland without this call cannot break the config.
      echo 'pcall(function() hl.on("hyprland.start", function() pcall(hl.exec_cmd, os.getenv("HOME") .. "/.local/bin/loq-center --daemon") end) end)'
    } > "$LUA_OWN"
    [ -z "$(tail -c1 "$LUA_MAIN")" ] || echo >> "$LUA_MAIN"
    {
      echo "$BEGIN"
      echo "pcall(dofile, [[$LUA_OWN]])"
      echo "$END"
    } >> "$LUA_MAIN"
    reload_hypr
    say "Hyprland rule added (backup: $LUA_MAIN.before-loq-center)"
  fi
elif [ -f "$CONF" ] && [ ! -f "$DATA/hypr/hyde.lua" ]; then
  [ -z "$(tail -c1 "$CONF")" ] || echo >> "$CONF"
  echo 'exec-once = $HOME/.local/bin/loq-center --daemon # loq-center' >> "$CONF"
  # Float and centre the window like the hyprland.lua path does. Each line ends in "# loq-center"
  # so that remove_hooks can delete it again.
  minor="$(hypr_minor)"
  if [ -n "$minor" ] && [ "$minor" -lt 53 ] 2>/dev/null; then
    echo 'windowrulev2 = float, class:^(loq-center|dev[.]loqcenter[.]App)$ # loq-center' >> "$CONF"
    echo 'windowrulev2 = center, class:^(loq-center|dev[.]loqcenter[.]App)$ # loq-center' >> "$CONF"
  else
    echo 'windowrule = float on, center on, match:class ^(loq-center|dev[.]loqcenter[.]App)$ # loq-center' >> "$CONF"
  fi
  if [ "$bind_key" -eq 1 ]; then
    echo 'bind = SUPER SHIFT, L, exec, $HOME/.local/bin/loq-center # loq-center' >> "$CONF"
    say "Shortcut added to userprefs.conf"
  fi
  reload_hypr
else
  say "No HyDE config recognised. Open LOQ Center from the app launcher."
fi

# Bring the plug-in / unplug watcher back if it was switched on before this update.
if grep -qs '"enabled": true' "$CONFIG/loq-center/auto.json" && [ -n "${WAYLAND_DISPLAY:-}${DISPLAY:-}" ]; then
  setsid -f "$BIN/loq-center" --daemon >/dev/null 2>&1 < /dev/null || true
fi

say "Done."
say "Open with SUPER+SHIFT+L (if added) or run: ~/.local/bin/loq-center"
if pgrep -u "$(id -u)" -f "$BIN/loq-center" >/dev/null 2>&1; then
  say "Close the currently open LOQ Center window and reopen it to apply the update."
fi
