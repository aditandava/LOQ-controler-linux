# LOQ Center: file guide

Dec 03, 2026 · @Yu

## How it works

The app runs as your user, and protected system changes go through one small root helper. This guide describes the small-module layout built on commit `1dc0950`.

&#91;embedded content: LOQ Center parts and what each one touches\]

### What happens on a click

1. A tab calls a feature function in the app.
2. For a protected change, the app runs `pkexec loq-center-helper` with an action name.
3. polkit lets your active session change power and device settings without a password. GPU changes always ask for one.
4. The helper makes the change and reports the result or the reason it refused.
5. The window refreshes its readings every few seconds.

### Build and install

1. You edit small part files in `app/`, `helper/`, `installer/` and `plugins/rgb/`. Each holds one function, one small class or a few constants.
2. `tools/build.py` joins them in the order each `manifest.txt` lists.
3. `loq_controller_install.sh` rebuilds in a temporary copy, checks the files and installs them.
4. It installs the helper in `/usr/local/libexec`, the app in `~/.local/bin`, plus the polkit rules, icon, menu entry, boot service, HyDE theme and Hyprland hooks.
5. `loq_rgb.sh` adds the optional RGB tab.

### GPU modes

| Mode | What the app does | Takes effect |
| --- | --- | --- |
| Integrated | Sets the firmware iGPU mode; the boot service switches NVIDIA off at each start. Uses envycontrol if there is no firmware mode | After reboot |
| Hybrid | Sets the firmware iGPU mode or screen switch back; restores the envycontrol setting if needed | After reboot |
| dGPU only | Sets the firmware screen switch (MUX). Uses envycontrol only without one, which may stay hybrid on Wayland | After reboot |

Switching is turned off on Ryzen 5 7235HS, Ryzen 7 7435HS and Intel Arc models.

### Small modules

Every part file is kept small: one job per file, about 30 lines at most. A part that used to be a larger file is now a folder of the same name, and its pieces are listed in the manifest in the same order. A piece is named after its first definition. Functions are cut only between top-level definitions. A large class is cut into several small mixin classes (for example `FanWheelInitMixin`, `FanWheelSpinMixin` and `FanWheelPaintMixin`), and the last piece of the folder joins them again under the original name (`class FanWheel(...)`), so the rest of the program does not change. Only a single function longer than 30 lines stays whole (`Window.__init__`, `ask_gpu`, the GPU compute update, a few drawing functions, the cooling functions), because one function cannot be cut across files. See `docs/ARCHITECTURE.md` for how to add or split a module.

## Sizes

All 275 unit tests run without failures, though firmware-specific hardware paths remain unverified on real hardware. The `app/` folder now holds 262 Python part files (plus `manifest.txt`), `helper/` holds 50, `installer/` holds 23, and the RGB plugin holds 48.

| Folder | Files | Bytes | Lines | Holds |
| --- | --- | --- | --- | --- |
| `src/` | 4 | 452,983 | 8,881 | Built files the installer installs |
| `app/` | 263 | 330,576 | 7,817 | The window and its logic (small parts) |
| `tests/` | 44 | 159,708 | 3,663 | Automated tests |
| (top level) | 6 | 117,327 | 2,751 | README, licence, installers, Makefile |
| `plugins/` | 58 | 101,469 | 2,687 | RGB keyboard plugin |
| `assets/` | 8 | 84,222 | 223 | Wallpapers, permissions, theme template |
| `docs/` | 2 | 58,607+ | 744+ | Architecture notes and this file guide |
| `helper/` | 51 | 49,104 | 1,304 | Root helper (small parts) |
| `installer/` | 24 | 19,988 | 501 | Installer parts (small parts) |
| `tools/` | 7 | 6,183 | 158 | Build and check scripts |
| `icon/` | 1 | 1,790 | 40 | App icon |

### Built files

These are generated from the part files, so edit the parts, not these.

| File | Bytes | Lines | Built from |
| --- | --- | --- | --- |
| `src/loq-center` | 402,165 | 7,563 | `app/` plus the wallpapers |
| `src/loq-center-helper` | 47,636 | 1,252 | `helper/` |
| `src/dev.loqcenter.policy` | 2,348 | 49 | Copy of the file in `assets/` |
| `src/loq-center.dcol` | 834 | 17 | Copy of the file in `assets/` |
| `loq_controller_install.sh` | 19,470 | 476 | `installer/` |
| `loq_rgb.sh` | 53,310 | 1,386 | RGB installer parts, rules and plugin |
| `plugins/rgb/rgb.py` | 46,485 | 1,241 | `plugins/rgb/parts/` |

## app/ (the window)

262 small Python files, joined into `src/loq-center`. It runs as your normal user. Each file holds one function, one small class or a few related constants, so any change touches a few lines in one place. A bold row is the old larger file; the rows under it are its pieces, in join order.

### core/

| File (in app/) | Lines | Bytes | What it does |
| --- | --- | --- | --- |
| `core/header.py` | 40 | 1,203 | LOQ Center: a control panel for Lenovo LOQ and Legion laptops on Linux |
| **`core/paths/`** | | | Version number, file locations and PATH-resolved `ENVYCONTROL` |
| `core/paths/version.py` | 28 | 616 | Defines `VERSION`, `SYS`, `PROC`, `HELPER` … |
| `core/paths/data_dir.py` | 21 | 431 | Defines `DATA_DIR`, `PLUGIN_DIR`, `CACHE_DIR`, `LOG_FILE` … |
| **`core/labels/`** | | | Names shown for charge modes, performance modes and switches |
| `core/labels/charge_labels.py` | 30 | 1,737 | Defines `CHARGE_LABELS`, `PROFILE_LABELS`, `PROFILE_HELP`, `CHARGER_ONLY` … |
| `core/labels/toggle_labels.py` | 3 | 67 | Defines `TOGGLE_LABELS` |
| **`core/idle_defaults/`** | | | Sleep time presets and the default hypridle config |
| `core/idle_defaults/idle_presets.py` | 9 | 271 | Defines `IDLE_PRESETS` |
| `core/idle_defaults/default_hypridle_template.py` | 34 | 616 | Defines `DEFAULT_HYPRIDLE_TEMPLATE` |
| `core/files.py` | 20 | 402 | A user-facing failure message |
| **`core/process/`** | | | Logging, running commands, calling the root helper |
| `core/process/log.py` | 15 | 544 | Append a line to ~/.cache/loq-center/log (kept small). Never raises |
| `core/process/guarded.py` | 21 | 872 | Runs call(*args) and never lets an error out. Returns True when the call worked |
| `core/process/run.py` | 17 | 585 | Run a command and never raise. Returns (code, stdout, stderr) |
| `core/process/helper.py` | 15 | 653 | Run the root helper through polkit. timeout=None means never interrupt it |
| `core/main.py` | 21 | 599 | Defines `main` |

### features/ (reading and changing the system)

| File (in app/) | Lines | Bytes | What it does |
| --- | --- | --- | --- |
| **`features/battery/estimate/`** | | | Time left or time to full, from smoothed power |
| `features/battery/estimate/power_window.py` | 26 | 1,115 | Defines `POWER_WINDOW`, `power_samples`, `BATTERY_CARE_PERCENT`, `smoothed_power` … |
| `features/battery/estimate/battery_hours.py` | 20 | 1,015 | Hours until empty, or until charging stops at `stop` percent. None when unknown |
| **`features/battery/info/`** | | | Battery facts and whether the charger is plugged in |
| `features/battery/info/batteries.py` | 10 | 301 | Defines `batteries` |
| `features/battery/info/battery_info.py` | 36 | 1,225 | Defines `battery_info` |
| `features/battery/info/on_ac.py` | 7 | 175 | Defines `on_ac` |
| **`features/battery/charge/`** | | | Reads and sets the charging mode |
| `features/battery/charge/ideapad_dir.py` | 28 | 1,212 | Defines `ideapad_dir`, `charge_info` |
| `features/battery/charge/charge_note.py` | 27 | 1,085 | Explains the selected mode and what the battery is really doing |
| **`features/idle/hypridle/`** | | | Starts, stops and configures `hypridle` |
| `features/idle/hypridle/hypridle_running.py` | 30 | 1,044 | Defines `hypridle_running`, `ensure_hypridle_conf`, `restart_hypridle` |
| `features/idle/hypridle/stop_hypridle.py` | 5 | 143 | Defines `stop_hypridle` |
| **`features/idle/timer/`** | | | Reads and sets the sleep timer |
| `features/idle/timer/classify_listener.py` | 13 | 265 | Defines `classify_listener` |
| `features/idle/timer/idle_info.py` | 26 | 1,163 | Detects current sleep timeout in minutes (5, 10, 30, or 0 for Never) |
| `features/idle/timer/set_idle.py` | 41 | 1,551 | Defines `set_idle` |
| **`features/performance/detect/`** | | | Which performance modes and cooling the laptop offers |
| `features/performance/detect/platform_profile_nodes.py` | 21 | 964 | (profile_path, choices_path). The Lenovo class device comes first, then the legacy ACPI file |
| `features/performance/detect/cooling_available.py` | 24 | 780 | Defines `cooling_available`, `override_state` |
| **`features/performance/profiles/`** | | | Lists and sets performance modes |
| `features/performance/profiles/mode_row.py` | 25 | 962 | Always the same order: Quiet, Balanced, Performance, Max power, Cooling, Ultra saver |
| `features/performance/profiles/profile_info.py` | 22 | 875 | Defines `profile_info` |
| `features/performance/profiles/set_profile.py` | 20 | 1,070 | Defines `set_profile` |
| `features/toggles.py` | 18 | 459 | Defines `toggle_info`, `set_toggle` |
| **`features/brightness/`** | | | Screen and keyboard light through `brightnessctl` |
| `features/brightness/led_info.py` | 21 | 633 | Defines `led_info`, `backlight_info` |
| `features/brightness/keyboard_info.py` | 25 | 696 | Defines `keyboard_info`, `set_led`, `set_brightness` |
| `features/brightness/set_keyboard.py` | 8 | 205 | Defines `set_keyboard` |
| **`features/display/`** | | | Monitors and refresh rate |
| `features/display/monitors.py` | 30 | 1,022 | Defines `monitors`, `internal_monitor`, `refresh_options` |
| `features/display/display_info.py` | 8 | 216 | Defines `display_info` |
| `features/display/set_refresh.py` | 28 | 1,310 | Defines `set_refresh` |
| **`features/graphics/status/`** | | | NVIDIA state, screen wiring, envycontrol mode, `nvidia-smi` readings |
| `features/graphics/status/nvidia_state.py` | 26 | 899 | Reads sysfs only, so it never wakes a sleeping GPU |
| `features/graphics/status/gpu_stats.py` | 13 | 641 | Asks nvidia-smi. This wakes the GPU, so it only runs when the user asks |
| **`features/graphics/switching/`** | | | Decides what each GPU button does and blocks unsafe cases |
| `features/graphics/switching/set_gpu.py` | 26 | 710 | Defines `set_gpu`, `set_mux`, `set_envy_dgpu`, `GPU_LABELS` … |
| `features/graphics/switching/firmware_igpu.py` | 26 | 1,131 | The firmware's iGPU mode ("integrated", "hybrid" or "auto"), None without it |
| `features/graphics/switching/graphics_state.py` | 28 | 1,324 | Pass the last state as `known` to reuse its firmware answer (no root helper call) |
| `features/graphics/switching/no_dgpu_route.py` | 21 | 808 | True when the firmware has no screen switch and envycontrol is missing too |
| `features/graphics/switching/gpu_action.py` | 27 | 1,546 | What a GPU button does: ("none" | "blocked" | "mux" | "igpu" | "envy" | "envy_dgpu", message) |
| **`features/sensors/thermal/`** | | | CPU temperature and fan speeds |
| `features/sensors/thermal/cpu_temperature.py` | 20 | 573 | Defines `cpu_temperature`, `fan_speeds` |
| `features/sensors/thermal/fan_watcher.py` | 32 | 1,235 | Fan RPM through the root helper (acpi_call). One helper process serves the whole session |
| **`features/sensors/gpu_temp/`** | | | GPU temperature |
| `features/sensors/gpu_temp/gpu_temp_every.py` | 15 | 599 | Defines `GPU_TEMP_EVERY`, `hwmon_gpu_temperature` |
| `features/sensors/gpu_temp/gpu_temp.py` | 27 | 1,137 | GPU temperature for the Dashboard. It never wakes a sleeping NVIDIA GPU |
| **`features/sensors/gpu_monitor/`** | | | GPU load, clocks and VRAM for every vendor |
| `features/sensors/gpu_monitor/gpu_monitor.py` | 66 | 3,287 | `GpuMonitor`: iGPU, dGPU and VRAM readings without waking a sleeping NVIDIA GPU |
| `features/sensors/gpu_monitor/gpu_inventory.py` | 17 | 751 | Finds the GPUs and the active graphics mode (`igpu`, `hybrid`, `dgpu`) from sysfs only |
| `features/sensors/gpu_monitor/gpu_classify.py` | 41 | 1,291 | Builds a record per GPU and tells integrated from discrete |
| `features/sensors/gpu_monitor/gpu_drm_helpers.py` | 44 | 1,475 | DRM card lookup and whether the panel is wired to the dGPU |
| `features/sensors/gpu_monitor/gpu_card_name.py` | 15 | 791 | Readable GPU name from `pci.ids`, without waking the device |
| `features/sensors/gpu_monitor/gpu_hwmon_read.py` | 27 | 892 | Temperature, power and fan values from a GPU's `hwmon` |
| `features/sensors/gpu_monitor/intel_gpu_read.py` | 78 | 3,323 | Intel i915 / xe load, clocks and sensors from sysfs |
| `features/sensors/gpu_monitor/amd_gpu_read.py` | 67 | 2,702 | AMD amdgpu load, DPM clocks, sensors and VRAM from sysfs |
| `features/sensors/gpu_monitor/nvidia_gpu_helpers.py` | 73 | 3,029 | `nvidia-smi` field lists and number parsing |
| `features/sensors/gpu_monitor/nvidia_gpu_read.py` | 50 | 2,959 | NVIDIA load, VRAM, clocks, power and processes (`nvidia-smi`, `hwmon` fallback) |
| **`features/sensors/system/`** | | | CPU load, memory and a snapshot of all readings |
| `features/sensors/system/cpu_meter.py` | 28 | 905 | Defines `CpuMeter`, `memory_info` |
| `features/sensors/system/snapshot.py` | 14 | 747 | Defines `snapshot` (with optional on-demand sub-window `details`) |
| **`features/sensors/details/`** | | | Rolling history and on-demand telemetry for Dashboard sub-windows |
| `features/sensors/details/metric_history.py` | 40 | 1,317 | Rolling sample history and session min/avg/max (`MetricHistory`) |
| `features/sensors/details/proc_processes.py` | 70 | 2,483 | Top CPU and resident-memory processes read directly from `/proc` |
| `features/sensors/details/cpu_temp_details.py` | 27 | 1,139 | All readable `hwmon` temperature sensors sorted numerically |
| `features/sensors/details/cpu_load_details.py` | 73 | 2,910 | Per-core load %, user/sys/iowait split, load avg, clocks, governor and boost |
| `features/sensors/details/memory_details.py` | 37 | 1,339 | RAM, cache, slab, swap/ZRAM breakdown and top memory processes |
| `features/sensors/details/battery_details.py` | 30 | 1,082 | Battery energy (`Wh`), full/design capacity, voltage, temp and hardware info |
| `features/sensors/details/power_details.py` | 33 | 1,158 | User-readable CPU package watts via RAPL or `hwmon` |
| `features/sensors/details/detail_snapshot.py` | 16 | 550 | Collects detailed telemetry only for currently open sub-windows |
| **`features/sysinfo/pci/`** | | | Names of PCI devices |
| `features/sysinfo/pci/pci_ids_files.py` | 10 | 642 | Defines `PCI_IDS_FILES`, `PCI_SHORT` |
| `features/sysinfo/pci/pci_names.py` | 35 | 1,575 | Looks the ids (lower case hex, no 0x) up in pci.ids |
| `features/sysinfo/pci/short_device.py` | 30 | 1,359 | 'GA107M [GeForce RTX 3050 Ti Mobile]' becomes 'GeForce RTX 3050 Ti Mobile' |
| `features/sysinfo/hardware/units.py` | 29 | 977 | Defines `gib`, `size_text`, `cache_text` |
| `features/sysinfo/hardware/machine.py` | 29 | 1,436 | Defines `CHASSIS_TYPES`, `dmi_rows` |
| `features/sysinfo/hardware/processor.py` | 34 | 1,826 | The processor: model, cores, threads, clock and caches |
| `features/sysinfo/hardware/memory.py` | 16 | 714 | Installed memory as the system sees it. The brand of the modules needs root: see memory_modules |
| `features/sysinfo/hardware/storage.py` | 22 | 1,058 | Internal drives and USB sticks: model, size and kind |
| **`features/sysinfo/hardware/screen/`** | | | Screen panel facts |
| `features/sysinfo/hardware/screen/panel_makers.py` | 26 | 1,406 | Defines `PANEL_MAKERS`, `edid_info` |
| `features/sysinfo/hardware/screen/display_rows.py` | 21 | 851 | The screens that are connected: built-in panel first |
| `features/sysinfo/hardware/keyboard.py` | 24 | 1,426 | Keyboards the kernel knows. Firmware does not tell the keyboard's own model number |
| **`features/sysinfo/hardware/devices/`** | | | Battery, network and sound facts |
| `features/sysinfo/hardware/devices/battery_hw_rows.py` | 16 | 838 | Who made the battery and how big it was when new |
| `features/sysinfo/hardware/devices/device_rows.py` | 16 | 479 | Network and sound chips, named from the PCI list |
| `features/sysinfo/hardware/software.py` | 21 | 747 | Defines `OS_RELEASE`, `os_rows` |
| `features/sysinfo/report/gpu.py` | 26 | 1,555 | Every graphics chip: name, driver and memory. NVIDIA memory is read on request only |
| `features/sysinfo/report/sections.py` | 29 | 1,173 | The cards of the System tab: a list of (title, rows). A collector that fails is skipped |
| **`features/sysinfo/report/memory_modules/`** | | | Memory module details, read through the helper |
| `features/sysinfo/report/memory_modules/jedec_makers.py` | 29 | 1,225 | Defines `JEDEC_MAKERS`, `jedec_name`, `module_rows` |
| `features/sysinfo/report/memory_modules/memory_modules.py` | 12 | 460 | Asks the root helper for the memory chips' maker, part number and speed (needs the password) |
| `features/sysinfo/report/nvidia.py` | 20 | 938 | Asks nvidia-smi for the NVIDIA GPU's name, memory and driver. This wakes the GPU |
| **`features/presets/`** | | | Ultra saver, Battery saver, Daily and Performance presets |
| `features/presets/presets.py` | 11 | 475 | Defines `PRESETS` |
| `features/presets/apply_preset.py` | 32 | 1,275 | Defines `apply_preset` |
| **`features/smart_switch/config/`** | | | Loads, checks and saves charger and battery settings |
| `features/smart_switch/config/auto_file.py` | 28 | 716 | Defines `AUTO_FILE`, `AUTO_SOURCES`, `SWITCH_NAME`, `SWITCH_HINTS` … |
| `features/smart_switch/config/clean_auto_value.py` | 13 | 559 | A saved value that makes sense, or None, which means 'leave this setting alone' |
| `features/smart_switch/config/load_auto.py` | 29 | 1,006 | Defines `load_auto`, `save_auto` |
| `features/smart_switch/config/auto_choices.py` | 19 | 716 | The (value, label) pairs one drop-down offers, without "Keep" |
| `features/smart_switch/apply.py` | 44 | 1,742 | Applies the saved settings for "ac" or "battery". Only changes what is different |
| **`features/smart_switch/daemon/`** | | | Background watcher for plug and unplug |
| `features/smart_switch/daemon/daemon_lock_path.py` | 28 | 912 | Defines `daemon_lock_path`, `daemon_running`, `start_daemon` |
| `features/smart_switch/daemon/mtime.py` | 28 | 1,093 | Defines `_mtime`, `ensure_session_env` |
| `features/smart_switch/daemon/run_daemon.py` | 22 | 849 | Applies the saved settings whenever the charger is plugged in or unplugged |
| `features/smart_switch/daemon/daemon_main.py` | 18 | 483 | Defines `daemon_main` |

### ui/window/ (window, tabs, refresh)

| File (in app/) | Lines | Bytes | What it does |
| --- | --- | --- | --- |
| `ui/window/widgets/slim_scroll/constants.py` | 19 | 1,027 | Defines `SCROLL_STRIP`, `SCROLL_REST`, `SCROLL_HOVER`, `SCROLL_INSET` … |
| **`ui/window/widgets/slim_scroll/maths/`** | | | Scrollbar position calculations |
| `ui/window/widgets/slim_scroll/maths/scroll_ease.py` | 25 | 906 | Fast start, soft landing (0 to 1) |
| `ui/window/widgets/slim_scroll/maths/value_for_thumb.py` | 11 | 476 | The scroll position that puts the thumb's top edge at `top`. Inverse of thumb_geometry |
| `ui/window/widgets/slim_scroll/animation.py` | 69 | 2,743 | Fading, growing and gliding |
| `ui/window/widgets/slim_scroll/follow.py` | 28 | 999 | Shows the strip only while there is something to scroll, and wakes it when the page moves |
| `ui/window/widgets/slim_scroll/pointer.py` | 69 | 2,443 | Hover, drag, track clicks and the mouse wheel |
| **`ui/window/widgets/slim_scroll/drawing/`** | | | Scrollbar drawing |
| `ui/window/widgets/slim_scroll/drawing/scroll_pill.py` | 10 | 328 | Defines `scroll_pill` |
| `ui/window/widgets/slim_scroll/drawing/slim_scroll_drawing_mixin.py` | 33 | 1,346 | Paints the track and the thumb |
| `ui/window/widgets/slim_scroll/widget.py` | 50 | 2,463 | A scrolled window with the slim scrollbar on top. Put `.overlay` where the page goes |
| `ui/window/widgets/basic.py` | 57 | 1,756 | Small widget builders and show/hide |
| **`ui/window/widgets/logo/`** | | | The LOQ mark beside the title: draws the icon without its background, shows the version on hover and opens the GitHub page on click |
| `ui/window/widgets/logo/logo_constants.py` | 20 | 681 | Defines `REPO_URL`, `LOGO_ARCS`, `LOGO_CORE`, `LOGO_RING`, `LOGO_BROWSERS` |
| `ui/window/widgets/logo/page_commands.py` | 31 | 1,298 | Defines `page_commands`, `run_page_commands` |
| `ui/window/widgets/logo/logo_rgb.py` | 46 | 1,727 | Defines `logo_rgb`, `draw_logo` |
| `ui/window/widgets/logo/logo_button_draw.py` | 29 | 1,359 | `LogoDrawMixin`: `__init__`, `on_draw`, `on_realize` |
| `ui/window/widgets/logo/logo_button_pointer.py` | 10 | 249 | `LogoPointerMixin`: `set_hover`, `on_release` |
| `ui/window/widgets/logo/open_page.py` | 21 | 790 | `LogoOpenMixin`: `open_page`, `page_failed` |
| `ui/window/widgets/logo/logo_button.py` | 3 | 194 | `LogoButton` joins the pieces above into one class |
| `ui/window/widgets/chrome.py` | 26 | 913 | Window frame: title row, tab bar, status line |
| `ui/window/widgets/plugins.py` | 27 | 1,092 | Plugin loading and plugin CSS |
| `ui/window/actions.py` | 65 | 2,112 | Background work, busy state, status line and dialogs |
| **`ui/window/theme_loader/`** | | | Loading the CSS and the per-tab wallpaper, and following HyDE as it changes them |
| `ui/window/theme_loader/load_theme.py` | 48 | 2,024 | `ThemeLoadMixin`: `load_theme`, `apply_scene` |
| `ui/window/theme_loader/on_theme_change.py` | 39 | 1,749 | `ThemeWatchMixin`: `on_theme_change`, `notify_theme`, `watch_theme`, `on_theme_file` … |
| `ui/window/theme_loader/theme_mixin.py` | 2 | 143 | `ThemeMixin` joins the pieces above into one class |
| `ui/window/events.py` | 16 | 396 | Window key and close handlers |
| **`ui/window/subwindows/`** | | | Clickable Dashboard card sub-windows (rolling charts, breakdowns, quick actions) |
| **`ui/window/subwindows/sparkline/`** | | | Cairo rolling line-and-area sparkline widget (`SparklineWidget`) |
| `ui/window/subwindows/sparkline/sparkline_setup.py` | 43 | 1,595 | `SparklineSetupMixin`: `__init__`, `set_series`, `on_draw`, `paint` |
| `ui/window/subwindows/sparkline/bounds.py` | 27 | 1,000 | `SparklineMathMixin`: `_bounds`, `_points`, `_draw_guides` |
| `ui/window/subwindows/sparkline/draw_curve.py` | 40 | 1,376 | `SparklineCurveMixin`: `_draw_curve`, `_draw_bounds_text` |
| `ui/window/subwindows/sparkline/sparkline_widget.py` | 2 | 172 | `SparklineWidget` joins the pieces above into one class |
| `ui/window/subwindows/core_bars.py` | 61 | 2,501 | Cairo per-core CPU usage bar grid (`CoreBarsWidget`) |
| **`ui/window/subwindows/helpers/`** | | | Sub-window colours, summary formatting, grid builder and `WrapChoice` |
| `ui/window/subwindows/helpers/subwindow_titles.py` | 12 | 345 | Defines `SUBWINDOW_TITLES` |
| `ui/window/subwindows/helpers/subwin_color.py` | 23 | 832 | Defines `subwin_color`, `subwin_summary_text` |
| `ui/window/subwindows/helpers/subwin_fill_grid.py` | 18 | 618 | Defines `subwin_fill_grid` |
| `ui/window/subwindows/helpers/wrap_choice.py` | 28 | 1,306 | `WrapChoice`: `__init__`, `update` |
| `ui/window/subwindows/cpu_temp.py` | 58 | 2,844 | CPU Temperature sub-window builder and live updater |
| `ui/window/subwindows/cpu_load.py` | 65 | 3,382 | CPU Load sub-window builder and live updater |
| `ui/window/subwindows/memory.py` | 61 | 2,963 | Memory sub-window builder and live updater |
| **`ui/window/subwindows/gpu/`** | | | iGPU, dGPU and VRAM sub-windows: builders and live updaters (`SubGpuMixin`) |
| `ui/window/subwindows/gpu/gpu_mode_words.py` | 1 | 82 | Defines `_GPU_MODE_WORDS` |
| `ui/window/subwindows/gpu/fmt_mhz.py` | 8 | 207 | Defines `_fmt_mhz`, `_fmt_mib` |
| `ui/window/subwindows/gpu/build_gpu_subwin.py` | 37 | 1,694 | `SubGpuBuildMixin`: `_build_gpu_subwin`, `build_sub_igpu`, `build_sub_dgpu`, `build_sub_vram` |
| `ui/window/subwindows/gpu/update_clock_card.py` | 34 | 1,632 | `SubGpuCardsMixin`: `_update_clock_card`, `_update_gpu_procs` |
| `ui/window/subwindows/gpu/update_gpu_compute.py` | 71 | 3,926 | `SubGpuComputeMixin`: `_update_gpu_compute` |
| `ui/window/subwindows/gpu/update_sub_igpu.py` | 8 | 390 | `SubGpuUpdateMixin`: `update_sub_igpu`, `update_sub_dgpu` |
| `ui/window/subwindows/gpu/update_sub_vram.py` | 54 | 2,759 | `SubGpuVramMixin`: `update_sub_vram` |
| `ui/window/subwindows/gpu/sub_gpu_mixin.py` | 2 | 181 | `SubGpuMixin` joins the pieces above into one class |
| `ui/window/subwindows/battery.py` | 76 | 3,826 | Battery sub-window builder and live updater |
| `ui/window/subwindows/power.py` | 67 | 3,352 | Battery Power sub-window builder and live updater |
| **`ui/window/subwindows/manager/`** | | | Opens, pins, closes and updates Dashboard detail sub-windows (`SubWindowsMixin`) |
| `ui/window/subwindows/manager/subwin_hero_card.py` | 32 | 1,430 | `SubWindowsLayoutMixin`: `subwin_hero_card`, `subwin_grid` |
| `ui/window/subwindows/manager/open_subwindow.py` | 57 | 2,117 | `SubWindowsOpenMixin`: `open_subwindow` |
| `ui/window/subwindows/manager/update_subwindow.py` | 11 | 429 | `SubWindowsUpdateMixin`: `update_subwindow`, `update_subwindows` |
| `ui/window/subwindows/manager/sub_windows_mixin.py` | 2 | 267 | `SubWindowsMixin` joins the pieces above into one class |
| **`ui/window/tabs/dashboard/`** | | | Dashboard tab (clickable stats cards, fans, presets) |
| `ui/window/tabs/dashboard/build_dashboard.py` | 41 | 1,894 | `DashboardBuildMixin`: `build_dashboard` |
| `ui/window/tabs/dashboard/apply_gpu_layout.py` | 55 | 2,705 | `DashboardLayoutMixin`: `apply_gpu_layout`, `clickable_card` |
| `ui/window/tabs/dashboard/build_meter_card.py` | 40 | 2,027 | `DashboardCardMixin`: `build_meter_card` |
| `ui/window/tabs/dashboard/dashboard_mixin.py` | 2 | 133 | `DashboardMixin` joins the pieces above into one class |
| `ui/window/tabs/fan_card.py` | 34 | 1,536 | Dashboard fan box: CPU fan on the left, temperatures in the middle, GPU fan on the right |
| `ui/window/tabs/power.py` | 21 | 1,030 | Power tab (performance mode, charging, sleep timer) |
| `ui/window/tabs/smart_switch/build.py` | 60 | 2,472 | Smart Switch tab: layout |
| `ui/window/tabs/smart_switch/view.py` | 29 | 1,385 | Smart Switch tab: showing the settings |
| `ui/window/tabs/smart_switch/events.py` | 55 | 1,946 | Smart Switch tab: user changes |
| `ui/window/tabs/display/build.py` | 33 | 1,513 | Display tab: layout |
| `ui/window/tabs/display/background.py` | 42 | 1,544 | Display tab: window background |
| `ui/window/tabs/display/brightness.py` | 21 | 569 | Display tab: brightness slider |
| `ui/window/tabs/graphics/sensors.py` | 36 | 1,626 | Graphics tab: layout and NVIDIA sensors |
| **`ui/window/tabs/graphics/mode/`** | | | Graphics tab: GPU / MUX mode |
| `ui/window/tabs/graphics/mode/ask_gpu.py` | 78 | 4,898 | `GpuAskMixin`: `ask_gpu` |
| `ui/window/tabs/graphics/mode/ask_reboot.py` | 48 | 2,365 | `GpuRebootMixin`: `ask_reboot`, `refresh_gpu_mode` |
| `ui/window/tabs/graphics/mode/gpu_mode_mixin.py` | 2 | 89 | `GpuModeMixin` joins the pieces above into one class |
| **`ui/window/tabs/system/`** | | | System tab: what this computer is made of (read from the system, not typed in) |
| `ui/window/tabs/system/build_system.py` | 32 | 1,452 | `SystemBuildMixin`: `build_system`, `refresh_system`, `copy_report` |
| `ui/window/tabs/system/render_system.py` | 31 | 1,418 | `SystemRenderMixin`: `render_system` |
| `ui/window/tabs/system/read_memory_modules.py` | 35 | 1,159 | `SystemReadMixin`: `read_memory_modules`, `read_nvidia_memory` |
| `ui/window/tabs/system/system_mixin.py` | 2 | 163 | `SystemMixin` joins the pieces above into one class |
| **`ui/window/refresh/loop/`** | | | Periodic refresh. show_data() hands the new data to the show_* mixins and sub-windows |
| `ui/window/refresh/loop/spin.py` | 33 | 1,733 | `RefreshSpinMixin`: `spin`, `spin_once`, `tick` |
| `ui/window/refresh/loop/on_dashboard.py` | 36 | 1,275 | `RefreshRunMixin`: `on_dashboard`, `check_theme`, `refresh` |
| `ui/window/refresh/loop/stat.py` | 23 | 1,137 | `RefreshShowMixin`: `stat`, `show_data` |
| `ui/window/refresh/loop/refresh_mixin.py` | 2 | 154 | `RefreshMixin` joins the pieces above into one class |
| **`ui/window/refresh/dashboard/`** | | | Fills the dashboard, updates rolling metric history and the title row |
| `ui/window/refresh/dashboard/show_stats.py` | 37 | 2,188 | `ShowStatsMixin`: `show_stats`, `show_source` |
| `ui/window/refresh/dashboard/show_gpu_cards.py` | 46 | 2,310 | `ShowGpuCardsMixin`: `show_gpu_cards` |
| `ui/window/refresh/dashboard/show_dashboard_mixin.py` | 2 | 110 | `ShowDashboardMixin` joins the pieces above into one class |
| `ui/window/live/dashboard_live.py` | 52 | 2,598 | `LiveDashboardMixin`: a live graph on every card, counting numbers and warning edges |
| `ui/window/live/live_number.py` | 56 | 2,217 | `LiveNumber`: a card's big number eases to each new reading |
| **`ui/meters/spark/mini_spark/`** | | | `MiniSpark`: thin sliding live graph at the bottom of a Dashboard card |
| `ui/meters/spark/mini_spark/spark_setup.py` | 46 | 1,885 | `MiniSparkSetupMixin`: `__init__`, `set_series`, `step`, `on_draw` |
| `ui/meters/spark/mini_spark/trend.py` | 19 | 828 | `MiniSparkMathMixin`: `trend`, `bounds` |
| `ui/meters/spark/mini_spark/spark_paint.py` | 70 | 2,954 | `MiniSparkPaintMixin`: `paint` |
| `ui/meters/spark/mini_spark/mini_spark.py` | 4 | 346 | `MiniSpark` joins the pieces above into one class |
| `ui/meters/spark/spark_style.py` | 59 | 2,780 | Card colours and the warm/hot limits per card (`CARD_LIMITS`) |
| `ui/window/refresh/fans.py` | 20 | 879 | Fills the Dashboard fan box |
| `ui/window/refresh/power.py` | 60 | 2,933 | Fills the Power tab |
| `ui/window/refresh/hardware.py` | 55 | 2,357 | Fills the Display, Graphics and Smart Switch tabs and the switches |
| `ui/window/size.py` | 30 | 1,298 | Defines `WINDOW_SIZE`, `WINDOW_MARGIN`, `window_size`, `WindowFitMixin` |
| `ui/window/window.py` | 89 | 3,955 | The LOQ Center window. Its behaviour lives in the mixins under ui/window/ |

### ui/ (drawings, theme, controls)

| File (in app/) | Lines | Bytes | What it does |
| --- | --- | --- | --- |
| `ui/theme/colors.py` | 17 | 599 | Defines `BASE_COLORS`, `THEME_WATCHED`, `THEME_SETTLE_MS` |
| `ui/theme/rules/window.py` | 34 | 2,154 | Defines `RULES_WINDOW` |
| `ui/theme/rules/buttons.py` | 18 | 864 | Defines `RULES_BUTTONS` |
| `ui/theme/rules/bars_tabs.py` | 23 | 1,414 | Defines `RULES_BARS_TABS` |
| `ui/theme/rules/smart_switch.py` | 23 | 1,335 | Defines `RULES_SMART_SWITCH` |
| `ui/theme/rules/switch.py` | 25 | 1,469 | Defines `RULES_SWITCH` |
| `ui/theme/rules/menu.py` | 9 | 288 | Defines `RULES_MENU` |
| `ui/theme/rules/subwindow.py` | 10 | 443 | Defines `RULES_SUBWINDOW` |
| `ui/theme/rules/bento.py` | 12 | 905 | Each Dashboard card gets its own colour and corners (`RULES_BENTO`) |
| `ui/theme/rules/live.py` | 8 | 408 | Card edges that turn amber or red when a reading gets high (`RULES_LIVE`) |
| `ui/theme/rules/combined.py` | 4 | 142 | Defines `RULES` |
| `ui/theme/build.py` | 24 | 1,301 | Defaults, overridden only by well-formed colour lines from the wallbash theme |
| **`ui/background/look/`** | | | Saved background choice |
| `ui/background/look/look_file.py` | 30 | 939 | Defines `LOOK_FILE`, `BACKGROUNDS`, `TAB_SCENES`, `DEFAULT_SCENE` … |
| `ui/background/look/save_look.py` | 27 | 905 | Defines `save_look`, `background_source`, `scene_class` |
| `ui/background/scenes.py` | 27 | 1,098 | {scene name: PNG path} for the built-in wallpapers, drawn once into the cache. {} if none work |
| **`ui/background/art/`** | | | Generated background art |
| `ui/background/art/hex_rgb.py` | 19 | 705 | Defines `hex_rgb`, `mix`, `write_png` |
| `ui/background/art/draw_art.py` | 51 | 2,301 | Draws a night landscape (sky, moon, stars, mountains) in the theme colours |
| **`ui/background/picture/`** | | | Prepares your own picture |
| `ui/background/picture/scale_picture.py` | 7 | 288 | A smaller copy, so that large wallpapers do not slow the window down |
| `ui/background/picture/prepare_background.py` | 31 | 1,172 | A PNG in the cache that is ready to use behind the window, or None for plain |
| `ui/start_gui.py` | 29 | 943 | Defines `start_gui` |
| `ui/controls/choice.py` | 32 | 1,284 | A row of buttons where the active one is highlighted |
| `ui/controls/dropdown.py` | 35 | 1,364 | A compact drop-down with the same update(options, active) shape as Choice |
| **`ui/fan_wheel/speed/`** | | | Turns speed into motion and colour |
| `ui/fan_wheel/speed/fan_rpm_full.py` | 30 | 1,213 | Defines `FAN_RPM_FULL`, `FAN_BLADES`, `FAN_FPS`, `fan_level` … |
| `ui/fan_wheel/speed/flow_rate_for.py` | 11 | 482 | Streams of air: turns per second |
| **`ui/fan_wheel/housing/`** | | | Fan casing |
| `ui/fan_wheel/housing/fan_circle.py` | 17 | 574 | Defines `fan_circle`, `metal` |
| `ui/fan_wheel/housing/draw_housing.py` | 33 | 1,461 | The still parts: shadow, rim, the groove for the speed line and the well |
| **`ui/fan_wheel/rotor/glow/`** | | | Glow and blur |
| `ui/fan_wheel/rotor/glow/draw_dial.py` | 26 | 865 | One thin line in the groove, three quarters of a circle at most: it grows with the |
| `ui/fan_wheel/rotor/glow/draw_blur_disc.py` | 8 | 324 | At high speed the blades melt into a faint, see-through disc |
| **`ui/fan_wheel/rotor/blades/`** | | | Blades |
| `ui/fan_wheel/rotor/blades/blade_back.py` | 15 | 907 | The circle through three points: its centre, radius, the angles of the first and |
| `ui/fan_wheel/rotor/blades/draw_blades.py` | 50 | 2,316 | Fifteen slender metal blades. The light stands still at the top left, so each blade |
| `ui/fan_wheel/rotor/trails.py` | 18 | 801 | Two faint reflections that glide around the rim of the well |
| `ui/fan_wheel/rotor/airflow.py` | 35 | 1,443 | Fine threads of air that spiral from the middle out to the rim. A faster fan makes them |
| **`ui/fan_wheel/rotor/hub/`** | | | Centre hub |
| `ui/fan_wheel/rotor/hub/draw_hub.py` | 31 | 1,213 | A polished metal cap with fine brushed rings, then the glass over the whole fan |
| `ui/fan_wheel/rotor/hub/draw_hub_mark.py` | 22 | 850 | The small dot on the hub that shows the turn. The only part of the hub drawn live |
| **`ui/fan_wheel/drawing/`** | | | Draws one fan |
| `ui/fan_wheel/drawing/fan_no_reading.py` | 24 | 768 | Defines `FAN_NO_READING`, `fan_tint`, `fan_light`, `fan_space` |
| `ui/fan_wheel/drawing/draw_fan_base.py` | 28 | 1,178 | The parts that do not turn: body and speed line |
| `ui/fan_wheel/drawing/fan_layer_steps.py` | 27 | 1,053 | Defines `FAN_LAYER_STEPS`, `layer_level`, `new_layer`, `bake_housing` |
| `ui/fan_wheel/drawing/bake_rotor_steps.py` | 24 | 1,074 | The layers that turn, and the top layer that does not, drawn for one speed level |
| `ui/fan_wheel/drawing/paint_turned.py` | 10 | 304 | Draws a baked layer turned by `turn` radians round the middle of the fan |
| `ui/fan_wheel/drawing/paint_fan.py` | 23 | 1,058 | One picture of a fan from baked layers, plus the two things that change every frame: |
| **`ui/fan_wheel/widget/`** | | | Animated fan |
| `ui/fan_wheel/widget/fan_min_fps.py` | 10 | 355 | Defines `FAN_MIN_FPS`, `FAN_MAX_HEIGHT`, `fan_height` |
| **`ui/fan_wheel/widget/fan_wheel/`** | | | A fan on the Dashboard. It spins faster and changes colour as the real fan speeds up |
| `ui/fan_wheel/widget/fan_wheel/fan_init.py` | 38 | 2,017 | `FanWheelInitMixin`: `__init__`, `on_resize`, `apply_height` |
| `ui/fan_wheel/widget/fan_wheel/set_rpm.py` | 40 | 1,966 | `FanWheelSpinMixin`: `set_rpm`, `step`, `turn_for` |
| `ui/fan_wheel/widget/fan_wheel/on_draw.py` | 46 | 2,563 | `FanWheelPaintMixin`: `on_draw`, `paint` |
| `ui/fan_wheel/widget/fan_wheel/layers_stale.py` | 27 | 1,180 | `FanWheelCacheMixin`: `layers_stale`, `rebuild_step` |
| `ui/fan_wheel/widget/fan_wheel/fan_wheel.py` | 2 | 190 | `FanWheel` joins the pieces above into one class |
| `ui/meters/shared/colours.py` | 24 | 1,289 | Defines `meter_hex`, `METER_NO_READING`, `METER_TEMP_STOPS` |
| `ui/meters/shared/sizes.py` | 14 | 761 | Defines `METER_ROUND`, `METER_FPS`, `METER_BOX`, `METER_SIZE` … |
| **`ui/meters/shared/maths/`** | | | Meter calculations |
| `ui/meters/shared/maths/meter_clamp.py` | 29 | 924 | Defines `meter_clamp`, `meter_mix`, `meter_ramp`, `meter_phase` … |
| `ui/meters/shared/maths/meter_bump.py` | 20 | 716 | A smooth 0 - 1 - 0 swell over one loop |
| `ui/meters/shared/view.py` | 14 | 579 | What a picture needs to draw one frame |
| **`ui/meters/shared/drawing/`** | | | Drawing helpers |
| `ui/meters/shared/drawing/meter_space.py` | 26 | 795 | Moves and scales `cr` so that the design box fills the middle of the area |
| `ui/meters/shared/drawing/meter_dot.py` | 26 | 645 | Defines `meter_dot`, `meter_line`, `meter_polyline` |
| `ui/meters/shared/drawing/meter_rounded.py` | 10 | 431 | Adds a rounded rectangle as a fresh path |
| **`ui/meters/shared/words/`** | | | Words for each reading |
| `ui/meters/shared/words/temp_level.py` | 30 | 874 | Defines `temp_level`, `temp_word`, `load_word`, `power_level` … |
| `ui/meters/shared/words/battery_words.py` | 11 | 403 | The Battery card's pill: '3h 07m', '1h 05m to ~80%', or the status without an estimate |
| **`ui/meters/memory/`** | | | Memory wave |
| `ui/meters/memory/memory_bubbles.py` | 21 | 785 | Defines `MEMORY_BUBBLES`, `memory_surface`, `memory_wave`, `memory_line` |
| `ui/meters/memory/draw_meter_memory.py` | 44 | 1,849 | Defines `draw_meter_memory` |
| **`ui/meters/load/`** | | | CPU load rings |
| `ui/meters/load/load_bars.py` | 7 | 276 | Defines `LOAD_BARS` |
| `ui/meters/load/draw_meter_load.py` | 41 | 1,618 | Defines `draw_meter_load` |
| **`ui/meters/temp/`** | | | CPU temperature gauge |
| `ui/meters/temp/temp_ticks.py` | 11 | 622 | Defines `TEMP_TICKS`, `TEMP_START`, `TEMP_SWEEP`, `TEMP_EMBERS` |
| `ui/meters/temp/draw_meter_temp.py` | 33 | 1,623 | Defines `draw_meter_temp` |
| **`ui/meters/battery/`** | | | Battery cells |
| `ui/meters/battery/battery_cells.py` | 9 | 460 | Defines `BATTERY_CELLS`, `BATTERY_BOLT` |
| `ui/meters/battery/draw_meter_battery.py` | 52 | 2,037 | Defines `draw_meter_battery` |
| **`ui/meters/power/`** | | | Battery power wave |
| `ui/meters/power/power_middle.py` | 25 | 1,335 | Defines `POWER_MIDDLE`, `POWER_PERIOD`, `POWER_WAVE_SECONDS`, `POWER_WAVE_HEIGHT` … |
| `ui/meters/power/power_points.py` | 12 | 545 | The points of wave `index` across `width` pixels. `scale` turns design height into pixels |
| `ui/meters/power/draw_meter_power.py` | 38 | 1,666 | Defines `draw_meter_power` |
| **`ui/meters/gpu_die/`** | | | GPU chip die (iGPU and dGPU cards) |
| `ui/meters/gpu_die/gpu_die_cores.py` | 9 | 570 | Defines `GPU_CORE_ORDER`, `GPU_CORES`, `GPU_CORE_PITCH`, `GPU_CORE_SIZE` |
| `ui/meters/gpu_die/draw_gpu_die.py` | 51 | 2,349 | A chip die inside the load ring: 16 shader cores light up with the load, a shimmer sweeps over them and pulses run in along the pins |
| **`ui/meters/igpu/`** | | | iGPU load |
| `ui/meters/igpu/draw_meter_igpu.py` | 8 | 324 | Defines `draw_meter_igpu` (the chip die in sky blue) |
| **`ui/meters/dgpu/`** | | | dGPU load |
| `ui/meters/dgpu/draw_meter_dgpu.py` | 8 | 324 | Defines `draw_meter_dgpu` (the chip die in orange) |
| **`ui/meters/vram/`** | | | VRAM memory matrix |
| `ui/meters/vram/vram_cells.py` | 19 | 977 | Defines `VRAM_SEGMENTS`, `VRAM_COLS`, `VRAM_ROWS`, `vram_hash`, `vram_cell_path` … |
| `ui/meters/vram/draw_meter_vram.py` | 72 | 3,222 | Round window of memory cells that fill from the bottom with a rippling top and blinking writes, inside a 24-piece percentage ring |
| **`ui/meters/widget/`** | | | Animated dashboard picture |
| `ui/meters/widget/meter_draw.py` | 6 | 253 | Defines `METER_DRAW` |
| `ui/meters/widget/meter_art.py` | 57 | 2,388 | A picture on a Dashboard card that shows one reading and moves while the tab is open |

## helper/ (root actions)

50 small files, joined into `src/loq-center-helper`. It runs as root and accepts only the actions listed in `main/main.py`. A bold row is the old larger file; the rows under it are its pieces.

### helper/

| File (in helper/) | Lines | Bytes | What it does |
| --- | --- | --- | --- |
| `base/imports.py` | 30 | 980 | Root helper for LOQ Center, run through pkexec. Only whitelisted actions exist |
| **`base/constants/`** | | | File paths, PATH-resolved `ENVYCONTROL`, allowed values and firmware IDs |
| `base/constants/sys.py` | 30 | 630 | Defines `SYS`, `COOLING_STATE`, `CLEAN_ENV`, `ENVYCONTROL` … |
| `base/constants/mux_pending.py` | 28 | 653 | Defines `MUX_PENDING`, `GAMEZONE_GUID`, `MUX_MODES`, `MUX_LABELS` … |
| `base/constants/igpu_trying.py` | 29 | 764 | Defines `IGPU_TRYING`, `IGPU_TRIES`, `NVIDIA_MODULES`, `PROC_MODULES` … |
| `base/constants/ppd_names.py` | 3 | 97 | Defines `PPD_NAMES` |
| **`base/core/`** | | | Error type, one-at-a-time lock, `find_bin`, safe read and write |
| `base/core/fail.py` | 24 | 680 | Defines `Fail`, `exclusive`, `read` |
| `base/core/safe_read.py` | 24 | 503 | Defines `safe_read`, `write`, `safe_write`, `find_bin` |
| **`hardware/profile_nodes/`** | | | Finds performance mode and Lenovo kernel files |
| `hardware/profile_nodes/ideapad.py` | 26 | 1,055 | Defines `ideapad`, `platform_profile_nodes` |
| `hardware/profile_nodes/custom_profile_node.py` | 20 | 783 | The class device that accepts "custom". The legacy ACPI file rejects it since kernel 6.14 |
| **`hardware/fan_gpu_nodes/`** | | | Finds fan controls and `nvidia-smi` |
| `hardware/fan_gpu_nodes/wmi_fan_targets.py` | 17 | 560 | Fan RPM targets of the mainline lenovo_wmi_other driver. Writing 0 means automatic |
| `hardware/fan_gpu_nodes/legion_fan_nodes.py` | 14 | 384 | Defines `legion_fan_nodes` |
| **`hardware/memory_modules/`** | | | Reads memory module details |
| `hardware/memory_modules/smbios_memory_types.py` | 9 | 548 | Defines `SMBIOS_MEMORY_TYPES`, `SMBIOS_FORMS`, `SMBIOS_EMPTY` |
| `hardware/memory_modules/smbios_memory.py` | 27 | 1,192 | Maker, size, type and speed of one memory slot from a type 17 record. Serial numbers are left out |
| `hardware/memory_modules/read_memory.py` | 9 | 357 | Prints the memory slots as JSON |
| `charge.py` | 26 | 1,014 | Defines `set_charge` |
| **`fans/acpi/`** | | | Talks to Lenovo firmware through `acpi_call` |
| `fans/acpi/other_guid.py` | 30 | 920 | Defines `OTHER_GUID`, `ACPI_CALL`, `ACPI_LOCK`, `FULL_SPEED_ID` … |
| `fans/acpi/other_method.py` | 21 | 681 | Defines `other_method`, `acpi_call` |
| **`fans/control/`** | | | Fan speed readings and full speed |
| `fans/control/full_speed_get.py` | 24 | 739 | 0 or 1, or None when the firmware does not give a clear answer |
| `fans/control/watch_fans.py` | 13 | 437 | Prints the fan speeds every 2 seconds until the app closes its end of the pipe. Read only |
| `fans/control/set_fans_full.py` | 20 | 745 | Tries each full-speed interface and returns the name of the one that confirmed it |
| `power_limits.py` | 26 | 996 | Custom-mode CPU and GPU wattage settings. Temperature and time limits are left alone |
| `cooling/collect.py` | 45 | 1,823 | Defines `_collect_cooling_state` |
| `cooling/state.py` | 29 | 960 | Switches to Custom (purple) and remembers its own power limits the first time |
| `cooling/restore.py` | 51 | 1,893 | Defines `_restore_cooling` |
| **`cooling/limit_cpu/`** | | | Lowers CPU speed and power |
| `cooling/limit_cpu/cap_cooling_cpu.py` | 30 | 1,462 | Turbo off and low clocks. True when the kernel accepted a global cap |
| `cooling/limit_cpu/cap_cooling_rapl.py` | 21 | 948 | Lowers the Intel package power limits (PL1 / PL2) |
| **`cooling/limit_gpu/`** | | | Lowers GPU clocks (queries supported NVIDIA clocks with fallback) |
| `cooling/limit_gpu/nvidia_cooling_clocks.py` | 17 | 685 | Returns a 'min,cap' graphics clock string from supported clocks, or '210,900' fallback |
| `cooling/limit_gpu/cap_cooling_gpu.py` | 29 | 1,218 | Low Intel, AMD and NVIDIA clocks. Records an NVIDIA lock in `state` |
| `cooling/apply.py` | 43 | 1,737 | Defines `_apply_cooling` |
| **`profiles/write/`** | | | Writes a performance mode and checks it |
| `profiles/write/on_battery.py` | 7 | 191 | Defines `on_battery` |
| `profiles/write/write_profile.py` | 26 | 1,098 | Defines `_write_profile` |
| `profiles/max_power.py` | 32 | 1,590 | Defines `_apply_max_power` |
| `profiles/ultra_saver.py` | 39 | 2,167 | Quiet mode plus a CPU cap. Saved like Cooling, so any other mode puts everything back |
| `profiles/switch.py` | 23 | 614 | Defines `set_profile`, `set_toggle` |
| **`gpu/panel/`** | | | Which graphics chip drives the built-in screen |
| `gpu/panel/panel_on_nvidia.py` | 18 | 543 | Defines `panel_on_nvidia`, `envy` |
| `gpu/panel/panel_mode.py` | 15 | 566 | Which GPU drives the built-in screen right now: "hybrid" (Intel or AMD graphics), |
| **`gpu/mux/`** | | | Firmware screen switch for dGPU only, with safety checks |
| `gpu/mux/mux_read.py` | 27 | 1,068 | Defines `mux_read`, `mux_supported`, `mux_firmware`, `mux_unreachable` |
| `gpu/mux/dgpu_blocker.py` | 22 | 1,141 | Why dGPU only could leave a black screen right now, or None |
| `gpu/mux/mux_report.py` | 9 | 422 | Read-only check for the terminal. Changes nothing |
| `gpu/mux/set_mux.py` | 49 | 2,414 | Defines `set_mux` |
| **`gpu/envycontrol/`** | | | The `envycontrol` fallback |
| `gpu/envycontrol/envy_config.py` | 22 | 980 | What envycontrol has set up ("integrated", "hybrid" or "nvidia"), None without it |
| `gpu/envycontrol/set_gpu.py` | 29 | 1,137 | Defines `set_gpu`, `set_envy_dgpu` |
| **`gpu/igpu/`** | | | Firmware iGPU mode, boot step and unsupported hardware checks |
| `gpu/igpu/gamezone.py` | 28 | 946 | One GameZone call. The number the firmware answers, or None on an error |
| `gpu/igpu/set_igpu.py` | 28 | 1,215 | Defines `set_igpu`, `integrated_blocker`, `unsupported_graphics` |
| `gpu/igpu/switch_gpu.py` | 34 | 1,435 | The Integrated and Hybrid buttons. Uses the firmware's iGPU only mode when the |
| `gpu/igpu/bring_back.py` | 28 | 1,000 | Hybrid is set but the card is not there: tell the firmware and look again |
| `gpu/igpu/igpu_boot.py` | 25 | 950 | Runs at every startup, before the login screen. The firmware remembers iGPU only |
| `gpu/igpu/remove_nvidia.py` | 22 | 796 | Defines `remove_nvidia` |
| **`main/`** | | | The fixed list of allowed actions |
| `main/main.py` | 52 | 1,863 | Defines `main` |
| `main/entry_point.py` | 2 | 56 | Start-up code |

## installer/ (installer parts)

23 small files, joined into `loq_controller_install.sh`. Shell functions are one per file where the old file held several.

### installer/

| File (in installer/) | Lines | Bytes | What it does |
| --- | --- | --- | --- |
| `header.sh` | 27 | 1,193 | LOQ Center installer for EndeavourOS / Arch with Hyprland and HyDE |
| `lib/output.sh` | 13 | 494 | Function `say`, `die` |
| `lib/download.sh` | 25 | 637 | Function `fetch`, `get_source` |
| `lib/desktop.sh` | 13 | 462 | Only an icon cache that already exists needs a refresh; without one, GTK reads the folder directly |
| `lib/remove_hooks.sh` | 10 | 297 | Function `remove_hooks` |
| `uninstall.sh` | 23 | 1,034 | Script lines |
| `deps/pacman.sh` | 11 | 385 | Function `deps_pacman` |
| `deps/apt.sh` | 25 | 1,015 | Function `deps_apt` |
| `deps/dnf.sh` | 14 | 560 | Function `deps_dnf` |
| `deps/zypper.sh` | 14 | 610 | Function `deps_zypper` |
| `deps/other.sh` | 5 | 149 | Function `deps_other` |
| `deps/run.sh` | 20 | 589 | Function `check_python_version`, `install_deps` |
| **`deps/acpi_call/`** | | | Sets up the `acpi_call` kernel module |
| `deps/acpi_call/install_fan_module.sh` | 26 | 1,203 | Fan full speed on many LOQ models goes through the acpi_call kernel module |
| `deps/acpi_call/setup_secure_boot_signing.sh` | 59 | 2,649 | This creates a signing key, enrols it (needs one reboot) and rebuilds the module |
| `app/sources.sh` | 31 | 1,643 | Run from a copy of the project: build everything again, so an old src folder is never installed |
| `app/files.sh` | 7 | 457 | Script lines |
| `app/igpu_service.sh` | 21 | 802 | Integrated mode: at every startup, switch NVIDIA off again if the firmware is set to iGPU only |
| `app/icon.sh` | 29 | 900 | Function `install_icon` |
| `app/desktop_entry.sh` | 13 | 319 | Script lines |
| `hyde_theme.sh` | 12 | 412 | Script lines |
| **`hyprland_hooks/`** | | | Shortcut, autostart and window rules |
| `hyprland_hooks/key_taken.sh` | 11 | 437 | Function `key_taken` |
| `hyprland_hooks/hypr_minor.sh` | 57 | 2,708 | "windowrule = float on, match:class ...". Prints the minor number (0.53.1 -> 53), or nothing |
| `finish.sh` | 10 | 515 | Bring the plug-in / unplug watcher back if it was switched on before this update |

## plugins/rgb/ (optional RGB tab)

48 small files, joined into `plugins/rgb/rgb.py`. The RGB installer parts in `plugins/rgb/installer/` become `loq_rgb.sh` and are unchanged.

### plugins/rgb/parts/

| File (in plugins/rgb/parts/) | Lines | Bytes | What it does |
| --- | --- | --- | --- |
| `base/header.py` | 32 | 1,007 | LOQ RGB plugin for LOQ Center — self-contained 4-zone ITE RGB control |
| **`base/constants/`** | | | Supported keyboard IDs, effects and limits |
| `base/constants/sys.py` | 30 | 644 | Defines `SYS`, `ITE_RULES`, `ITE_VENDOR`, `ITE_PIDS` … |
| `base/constants/speed_opts.py` | 28 | 738 | Defines `SPEED_OPTS`, `HYDE_MODE_OPTS`, `DARK_SATURATION`, `DARK_VALUE` … |
| `base/style.py` | 14 | 372 | Defines `RGB_CSS` |
| **`state/`** | | | Loads and safely saves RGB settings |
| `state/rgberror.py` | 30 | 793 | Defines `RGBError`, `_read`, `file_stamp`, `_HEX_COLOUR` … |
| `state/copy_profile.py` | 26 | 1,090 | Defines `_copy_profile`, `load_state` |
| `state/load_hyde_mode.py` | 26 | 897 | "off", "light" or "dark" (default: "light") |
| `state/save_state.py` | 13 | 559 | Defines `save_state` |
| `device/rules.py` | 20 | 685 | Defines `rule_config` |
| `device/hidraw.py` | 21 | 708 | Defines `_hidraw_has_0xcc`, `find_hidraw` |
| `device/usb.py` | 29 | 856 | Defines `_usb_has_0xcc_hid`, `find_device` |
| **`colors/`** | | | Colour calculations |
| `colors/hex_to_rgb.py` | 26 | 866 | Defines `hex_to_rgb`, `luminance`, `contrast_fg`, `darker` … |
| `colors/is_grey.py` | 16 | 571 | Defines `is_grey`, `pick_tone` |
| `device/protocol.py` | 27 | 819 | 33-byte ITE 8295 HID Feature Report (Report ID 0xCC, command 0x16) |
| **`device/transport/`** | | | Sends colours to the keyboard |
| `device/transport/send_hidraw.py` | 8 | 172 | Defines `_send_hidraw` |
| `device/transport/send_pyusb.py` | 27 | 751 | Defines `_send_pyusb` |
| `device/transport/send_rgb.py` | 25 | 878 | Defines `send_rgb` |
| **`hyde_sync/`** | | | Sends HyDE theme colours to the keyboard |
| `hyde_sync/theme_shades.py` | 16 | 654 | Keyboard colours from theme.css: [main] or [main, alt] for each of the four zones |
| `hyde_sync/cache_shades.py` | 28 | 1,281 | The same from HyDE's own wallbash files, for a theme.css without keyboard colours |
| `hyde_sync/hyde_shades.py` | 30 | 926 | The HyDE shades available for each of the four zones, or None |
| `hyde_sync/hyde_sync_headless.py` | 8 | 319 | Called by HyDE after every theme / wallpaper / mode change (see assets/loq-center.dcol) |
| **`tab/mode_switch/motion/`** | | | Sliding and fading calculations |
| `tab/mode_switch/motion/mode_slide_seconds.py` | 27 | 868 | Defines `MODE_SLIDE_SECONDS`, `MODE_FADE_SECONDS`, `ease_out`, `ease_in_out` … |
| `tab/mode_switch/motion/mix_rgb.py` | 14 | 631 | Defines `mix_rgb`, `mix_palettes`, `blend_palette` |
| **`tab/mode_switch/icons/`** | | | Power, sun and moon icons |
| `tab/mode_switch/icons/draw_power_icon.py` | 26 | 793 | Defines `draw_power_icon`, `draw_sun_icon` |
| `tab/mode_switch/icons/draw_moon_icon.py` | 23 | 884 | Defines `draw_moon_icon`, `draw_mode_icon` |
| **`tab/mode_switch/drawing/`** | | | Selector drawing |
| `tab/mode_switch/drawing/mode_pad.py` | 25 | 897 | Defines `MODE_PAD`, `pill_path`, `draw_mode_labels` |
| `tab/mode_switch/drawing/draw_mode_switch.py` | 49 | 2,135 | The whole control. `palettes` holds four pill colours for each of the three modes |
| `tab/mode_switch/animate.py` | 46 | 1,763 | The sliding pill and the colour fade |
| `tab/mode_switch/colours.py` | 58 | 2,385 | The HyDE colours of the pill, and following a new theme |
| `tab/mode_switch/input.py` | 42 | 1,352 | Clicks, arrow keys, hover and focus |
| `tab/mode_switch/widget.py` | 55 | 2,474 | Off / Light / Dark: one control with a pill that slides to the picked mode |
| **`tab/controls_card/`** | | | Card 1: HyDE sync mode, effect, brightness, speed |
| `tab/controls_card/build_controls.py` | 45 | 2,239 | `ControlsBuildMixin`: `_build_controls` |
| `tab/controls_card/hw_work.py` | 19 | 927 | `ControlsHardwareMixin`: `_hw_work`, `_hw_done` |
| `tab/controls_card/controls_card_mixin.py` | 2 | 129 | `ControlsCardMixin` joins the pieces above into one class |
| **`tab/zones_card/`** | | | Card 2: the four keyboard zones |
| `tab/zones_card/build_zones.py` | 46 | 2,010 | `ZonesBuildMixin`: `_build_zones`, `_pick_color` |
| `tab/zones_card/zone_click.py` | 29 | 1,105 | `ZonesActionMixin`: `_zone_click`, `_set_all`, `_hyde_sync` |
| `tab/zones_card/zones_card_mixin.py` | 2 | 100 | `ZonesCardMixin` joins the pieces above into one class |
| **`tab/profiles_card/`** | | | Card 3: the four profile slots |
| `tab/profiles_card/build_profiles.py` | 39 | 1,687 | `ProfilesBuildMixin`: `_build_profiles` |
| `tab/profiles_card/draw_bar.py` | 27 | 1,019 | `ProfilesBarMixin`: `_draw_bar` |
| `tab/profiles_card/load_profile.py` | 20 | 666 | `ProfilesFileMixin`: `_load_profile`, `_save_profile` |
| `tab/profiles_card/profiles_card_mixin.py` | 2 | 124 | `ProfilesCardMixin` joins the pieces above into one class |
| **`tab/refresh/`** | | | Makes the widgets match the current settings, and follows HyDE while the tab is open |
| `tab/refresh/follow_theme.py` | 21 | 966 | `RefreshThemeMixin`: `_follow_theme`, `_theme_poll`, `_theme_changed` |
| `tab/refresh/refresh_ui.py` | 61 | 2,985 | `RefreshDrawMixin`: `_refresh_ui` |
| `tab/refresh/refresh_ui_mixin.py` | 2 | 155 | `RefreshUIMixin` joins the pieces above into one class |
| `tab/actions.py` | 44 | 1,493 | Changing settings and sending them to the keyboard |
| `tab/rgb_tab.py` | 19 | 596 | The "LOQ RGB" tab. Each card and its actions live in a mixin next to this file |
| `register.py` | 4 | 49 | Defines `register` |
| `cli.py` | 14 | 467 | Start-up code |

## Tests, tools, assets and other files

These 68 files test, build and describe the app. Sizes are in bytes.

### Top level, src/, docs/ and icon/

| File | Bytes | What it does |
| --- | --- | --- |
| `README.md` | 8,891 | Features, install, Secure Boot MOK guide and troubleshooting |
| `LICENSE` | 35,150 | Licence text |
| `Makefile` | 467 | Short commands: build, check, test, run, status |
| `.gitignore` | 19 | Keeps Python cache files out of Git |
| `loq_controller_install.sh` | 19,470 | Install, update and uninstall the app |
| `loq_rgb.sh` | 52,929 | Install or remove the RGB tab |
| `src/loq-center` | 339,409 | The built app |
| `src/loq-center-helper` | 47,636 | The built root helper |
| `src/dev.loqcenter.policy` | 2,348 | Permission rules to install |
| `src/loq-center.dcol` | 834 | HyDE colour template to install |
| `docs/ARCHITECTURE.md` | 11,183 | Where each part lives and how to edit it |
| `icon/loq-center.svg` | 1,790 | App icon |

### assets/ and tools/

| File | Bytes | What it does |
| --- | --- | --- |
| `assets/dev.loqcenter.policy` | 2,348 | Which actions need a password |
| `assets/loq-center.dcol` | 834 | HyDE colour template |
| `assets/wallpapers/dashboard.svg` | 20,387 | Dashboard tab background |
| `assets/wallpapers/power.svg` | 23,617 | Power tab background |
| `assets/wallpapers/auto.svg` | 7,219 | Smart Switch tab background |
| `assets/wallpapers/display.svg` | 8,917 | Display tab background |
| `assets/wallpapers/graphics.svg` | 18,430 | Graphics tab background |
| `assets/wallpapers/system.svg` | 2,470 | System tab background |
| `tools/build.py` | 1,369 | The build command |
| `tools/check.py` | 1,322 | Build, syntax (every part, and `bash -n` on every installer piece) and test checks |
| `tools/buildlib/__init__.py` | 36 | Marks the folder as a Python package |
| `tools/buildlib/join.py` | 1,169 | Joins part files |
| `tools/buildlib/targets.py` | 1,032 | List of files to build |
| `tools/buildlib/wallpapers.py` | 720 | Puts the wallpapers into the app |
| `tools/buildlib/paths.py` | 144 | Project folder and file permissions |

### tests/

| File (in tests/) | Bytes | What it covers |
| --- | --- | --- |
| `helpers.py` | 469 | Loads the built programs for testing |
| `case_sysinfo.py` | 1,809 | Shared setup: fake hardware |
| `case_meters.py` | 130 | Shared setup: dashboard pictures |
| `case_scrollbar.py` | 1,615 | Shared setup: scrollbar |
| `case_theme_follow.py` | 1,229 | Shared setup: theme following |
| `case_rgb.py` | 131 | Shared setup: RGB plugin |
| `case_hyde_sync.py` | 1,253 | Shared setup: HyDE sync |
| `case_mode_theme.py` | 1,963 | Shared setup: selector theme |
| `test_app.py` | 4,278 | General app behaviour |
| `test_stability.py` | 4,302 | One failure does not stop the rest |
| `test_subwindows.py` | 8,278 | Dashboard sub-windows, detail telemetry and clickable cards |
| `test_window_fit.py` | 1,738 | Window size |
| `test_dashboard_cards.py` | 2,338 | Dashboard cards |
| `test_meter_drawing.py` | 3,864 | Dashboard pictures |
| `test_no_undefined_names.py` | 1,759 | No undefined names in the built programs, and the Dashboard builds without errors |
| `test_gpu_meter_drawing.py` | 3,289 | GPU chip die and VRAM matrix pictures |
| `test_fan_animation.py` | 2,794 | Fan animation |
| `test_battery_charge.py` | 2,872 | Charging estimates |
| `test_battery_time.py` | 1,052 | Time left on battery |
| `test_helper_igpu.py` | 12,238 | Firmware iGPU mode, boot step and `find_bin` lookup |
| `test_helper_mux.py` | 2,959 | Screen switch checks |
| `test_graphics_amd_envy.py` | 14,965 | AMD and `envycontrol` cases |
| `test_hardware_variants.py` | 7,796 | Intel and AMD model variants, CPU and GPU cooling caps |
| `test_helper_memory.py` | 1,341 | Memory reading |
| `test_installer_hooks.py` | 3,346 | Hyprland lines the installer writes |
| `test_system_tab.py` | 1,716 | System tab |
| `test_sysinfo_machine.py` | 3,768 | Machine, processor and drive facts |
| `test_sysinfo_pci.py` | 2,799 | PCI device names |
| `test_sysinfo_peripherals.py` | 2,502 | Screen, keyboard and memory facts |
| `test_sysinfo_report.py` | 2,918 | Full system report |
| `test_theme_follow.py` | 1,364 | Window follows a new theme |
| `test_theme_watch.py` | 2,811 | Watching theme files |
| `test_scrollbar.py` | 4,442 | Scrollbar size and animation |
| `test_scrollbar_pointer.py` | 2,873 | Scrollbar mouse handling |
| `test_rgb_basics.py` | 2,073 | Keyboard packets and profiles |
| `test_rgb_damaged_state.py` | 3,723 | Damaged settings file |
| `test_rgb_hyde_sync.py` | 2,845 | HyDE colour sync |
| `test_rgb_installer.py` | 2,802 | RGB installer and rule |
| `test_rgb_mode_switch.py` | 2,053 | Off / Light / Dark selector |
| `test_rgb_mode_theme.py` | 3,874 | Selector theme change |
| `test_rgb_theme_follow.py` | 2,922 | RGB tab theme change |
| `test_rgb_tones.py` | 2,792 | Light and dark colour shades |
