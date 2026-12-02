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
