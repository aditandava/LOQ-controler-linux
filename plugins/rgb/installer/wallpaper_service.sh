# ------------------------------------------------------------------ wallpaper sync
# One small background program follows the wallpaper of any tool (HyDE, Caelestia, swww, hyprpaper,
# swaybg ...). With HyDE, the colours HyDE writes are used as before; the program only fills the gap.
UNIT_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user"
AUTOSTART_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/autostart"
say "Adding wallpaper sync"
# Remove what older versions installed (a path trigger), then start fresh.
systemctl --user disable --now loq-wallpaper-sync.path loq-wallpaper-sync.service >/dev/null 2>&1 || true
rm -f "$UNIT_DIR/loq-wallpaper-sync.path"
pkill -u "$(id -u)" -f 'rgb.py --wallpaper-watch' >/dev/null 2>&1 || true
if command -v systemctl >/dev/null && systemctl --user show-environment >/dev/null 2>&1; then
  mkdir -p "$UNIT_DIR"
  cat > "$UNIT_DIR/loq-wallpaper-sync.service" <<UNIT_EOF
[Unit]
Description=LOQ Center: keyboard and app colours follow the wallpaper

[Service]
ExecStart=/usr/bin/env python3 $PLUGIN --wallpaper-watch
Restart=on-failure
RestartSec=5

[Install]
WantedBy=default.target
UNIT_EOF
  { systemctl --user daemon-reload && systemctl --user enable loq-wallpaper-sync.service >/dev/null 2>&1 \
      && systemctl --user restart loq-wallpaper-sync.service; } \
    || say "Wallpaper sync was not started. Run: systemctl --user enable --now loq-wallpaper-sync"
else
  # No systemd user session (Void, Alpine, Artix with runit or OpenRC ...): start it with the desktop.
  mkdir -p "$AUTOSTART_DIR"
  cat > "$AUTOSTART_DIR/loq-wallpaper-sync.desktop" <<DESK_EOF
[Desktop Entry]
Type=Application
Name=LOQ Center wallpaper sync
Exec=/usr/bin/env python3 $PLUGIN --wallpaper-watch
NoDisplay=true
DESK_EOF
  nohup python3 "$PLUGIN" --wallpaper-watch >/dev/null 2>&1 &
  say "No systemd user session: wallpaper sync starts with your desktop (autostart entry)."
  say "If your Hyprland does not read autostart entries, add to hyprland.conf:  exec-once = python3 $PLUGIN --wallpaper-watch"
fi
