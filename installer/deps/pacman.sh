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

