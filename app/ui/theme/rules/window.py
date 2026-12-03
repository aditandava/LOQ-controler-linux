# CSS: Window, labels, scroll areas and cards.
RULES_WINDOW = """\
window.loq { background-color: @loq_bg; color: @loq_fg; }
window.loq label { color: @loq_fg; text-shadow: none; }
window.loq label.title { font-size: 18px; font-weight: 800; letter-spacing: 0.3px;
  text-shadow: 0 1px 8px alpha(@loq_bg, 0.9); }
window.loq label.chip, window.loq label.status { background-color: alpha(@loq_bg, 0.62);
  border: 1px solid alpha(@loq_fg, 0.08); border-radius: 999px; padding: 2px 10px; font-size: 11px; }
window.loq label.muted { color: @loq_muted; font-size: 11px; letter-spacing: 0.4px; }
window.loq label.heading { font-weight: bold; color: @loq_accent2; }
window.loq label.pill { background-color: alpha(@loq_accent, 0.16);
  border: 1px solid alpha(@loq_accent, 0.30); border-radius: 999px; padding: 0 7px; font-size: 10px; }
window.loq label.value { font-size: 17px; font-weight: 800; }
window.loq label.value.gauge { font-size: 14px; }  /* fits inside the gauges */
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
window.loq .card { background-color: alpha(@loq_surface, 0.58);
  border: 1px solid alpha(@loq_fg, 0.09); border-radius: 14px; padding: 9px 11px;
  box-shadow: inset 0 1px 0 alpha(@loq_fg, 0.06), 0 6px 18px alpha(black, 0.18);
  transition: border-color 200ms ease, background-color 200ms ease; }
window.loq .card.card-clickable:hover, window.loq .card.card-hover {
  border-color: alpha(@loq_accent, 0.55); }
"""


