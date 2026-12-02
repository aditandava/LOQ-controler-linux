# CSS: Clickable Dashboard cards and detail sub-windows.
RULES_SUBWINDOW = """\
window.loq .card-clickable {
  transition: border-color 150ms ease, background-color 150ms ease; }
window.loq .card-clickable.card-hover {
  border-color: alpha(@loq_accent, 0.72);
  background-color: alpha(@loq_surface, 0.78); }
window.loq.subwin .card { padding: 14px; border-radius: 16px; }
window.loq.subwin button { padding: 7px 10px; font-size: 12px; }
"""
