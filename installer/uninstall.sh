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

