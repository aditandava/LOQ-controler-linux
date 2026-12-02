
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
