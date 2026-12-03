# CSS: every Dashboard card has its own colour and its own corners, so the cards do not look alike.
BENTO_LOOKS = {  # card: (colour, corners: top-left, top-right, bottom-right, bottom-left)
    "cpu_temp": ("#ef8a3d", "36px 12px 36px 12px"), "cpu_use": ("#8b7cf6", "12px 28px 12px 12px"),
    "memory": ("#1f9e78", "28px 12px 12px 12px"), "igpu": ("#0ea5e9", "12px 12px 28px 12px"),
    "dgpu": ("#f97316", "12px 32px 12px 32px"), "vram": ("#3b82f6", "28px 12px 12px 28px"),
    "battery": ("#6aa832", "12px 12px 36px 12px"), "watts": ("#d99a2b", "12px 28px 12px 12px"),
    "fans": ("#64748b", "12px 12px 12px 28px")}
RULES_BENTO = "".join(
    f"window.loq .card.k-{key} {{ border-radius: {corners}; padding: 9px 12px;\n"
    f"  background-image: linear-gradient(140deg, alpha({colour}, 0.22), alpha({colour}, 0.0) 62%); }}\n"
    for key, (colour, corners) in BENTO_LOOKS.items()
) + ("window.loq label.value.gauge.hero { font-size: 26px; }\n"
   "window.loq .card label.value { font-size: 21px; }\n"
   "window.loq .card label.value.gauge { font-size: 16px; }\n"
   "window.loq .card label.pill { font-size: 11px; padding: 0 9px; }\n"
   "window.loq .card label.muted, window.loq .card label.caption { font-size: 12px; }\n")
