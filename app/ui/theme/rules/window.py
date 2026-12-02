# CSS: Window, labels, scroll areas and cards.
RULES_WINDOW = """\
window.loq { background-color: @loq_bg; color: @loq_fg; }
window.loq label { color: @loq_fg; text-shadow: none; }
window.loq label.title { font-size: 26px; font-weight: 800;
  text-shadow: 0 1px 8px alpha(@loq_bg, 0.9); }
window.loq label.chip, window.loq label.status { background-color: alpha(@loq_bg, 0.62);
  border: 1px solid alpha(@loq_fg, 0.10); border-radius: 999px; padding: 5px 14px; }
window.loq label.muted { color: @loq_muted; }
window.loq label.heading { font-weight: bold; color: @loq_accent2; }
window.loq label.pill { background-color: alpha(@loq_accent, 0.16);
  border: 1px solid alpha(@loq_accent, 0.30); border-radius: 999px; padding: 2px 11px; font-size: 12px; }
window.loq label.value { font-size: 26px; font-weight: 800; }
window.loq label.value.gauge { font-size: 19px; }  /* fits inside the gauges */
window.loq label.error { color: #ff8f8f; }
window.loq scrolledwindow, window.loq viewport, window.loq stack {
  background: none; border: none; box-shadow: none; }
window.loq scrolledwindow undershoot, window.loq scrolledwindow overshoot { background: none; }
window.loq scrollbar { background: transparent; border: none; box-shadow: none; }
window.loq scrollbar trough { background: transparent; border: none; min-width: 6px; min-height: 6px; }
window.loq scrollbar button { min-width: 0; min-height: 0; padding: 0; margin: 0; opacity: 0; }
window.loq scrollbar slider { min-width: 4px; min-height: 4px; border: none; border-radius: 999px;
  background-image: none; background-color: alpha(@loq_fg, 0.30);
  transition: background-color 160ms ease, min-width 160ms ease, min-height 160ms ease; }
window.loq scrollbar slider:hover, window.loq scrollbar slider:active {
  background-color: @loq_accent; }
tooltip, tooltip.background { background-color: transparent; }
tooltip > box, tooltip decoration { background-color: @loq_surface; border-radius: 12px; }
tooltip label { color: @loq_fg; padding: 4px 6px; }
window.loq .card { background-color: alpha(@loq_surface, 0.60);
  border: 1px solid alpha(@loq_fg, 0.14); border-radius: 20px; padding: 18px; }
"""


