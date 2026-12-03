# CSS: every Dashboard card has its own colour and its own corners, so the cards do not look alike.
BENTO_LOOKS = {  # card: (colour, corners: top-left, top-right, bottom-right, bottom-left)
    "cpu_temp": ("#ef8a3d", "22px 8px 22px 8px"), "cpu_use": ("#8b7cf6", "8px 18px 8px 8px"),
    "memory": ("#1f9e78", "18px 8px 8px 8px"), "igpu": ("#0ea5e9", "8px 8px 18px 8px"),
    "dgpu": ("#f97316", "8px 20px 8px 20px"), "vram": ("#3b82f6", "18px 8px 8px 18px"),
    "battery": ("#6aa832", "8px 8px 22px 8px"), "watts": ("#d99a2b", "8px 18px 8px 8px"),
    "fans": ("#64748b", "8px 8px 8px 18px")}
RULES_BENTO = "".join(
    f"window.loq .card.k-{key} {{ border-radius: {corners};\n"
    f"  background-image: linear-gradient(140deg, alpha({colour}, 0.16), alpha({colour}, 0.0) 58%); }}\n"
    for key, (colour, corners) in BENTO_LOOKS.items()
) + "window.loq label.value.gauge.hero { font-size: 22px; }\n"
