# ------------------------------------------------------------------ uninstall
if [ "${1:-}" = "--uninstall" ]; then
  say "Removing LOQ RGB plugin and udev rules"
  systemctl --user disable --now loq-wallpaper-sync.path loq-wallpaper-sync.service >/dev/null 2>&1 || true
  rm -f "${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user/loq-wallpaper-sync".{service,path}
  rm -f "${XDG_CONFIG_HOME:-$HOME/.config}/autostart/loq-wallpaper-sync.desktop"
  pkill -u "$(id -u)" -f 'rgb.py --wallpaper-watch' >/dev/null 2>&1 || true
  rm -f "$PLUGIN" "$CONFIG/rgb-enabled"
  rmdir "$PLUGIN_DIR" 2>/dev/null || true
  sudo rm -f "$RULES" "$OLD_RULES"
  sudo udevadm control --reload-rules 2>/dev/null || true
  sudo udevadm trigger --subsystem-match=usb --subsystem-match=hidraw 2>/dev/null || true
  say "Done. The LOQ RGB tab disappears next time LOQ Center opens."
  exit 0
fi

[ -z "${1:-}" ] || die "Unknown option: $1"

