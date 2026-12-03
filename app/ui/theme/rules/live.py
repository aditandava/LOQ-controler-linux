# CSS: Dashboard card edges that turn amber or red when a reading gets high.
RULES_LIVE = """\
window.loq .card-live { transition: border-color 450ms ease, box-shadow 450ms ease; }
window.loq .card.card-warm { border-color: alpha(#f5a524, 0.60);
  box-shadow: 0 0 10px alpha(#f5a524, 0.14); }
window.loq .card.card-hot { border-color: alpha(#ef4444, 0.82);
  box-shadow: 0 0 12px alpha(#ef4444, 0.26); }
"""
