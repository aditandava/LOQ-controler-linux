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

