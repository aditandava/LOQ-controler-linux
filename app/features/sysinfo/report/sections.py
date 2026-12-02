# --------------------------------------------------------- system report: all the cards

def system_report():
    """The cards of the System tab: a list of (title, rows). A collector that fails is skipped."""
    sections = []
    for title, collect in (("Machine", dmi_rows), ("Processor", cpu_rows), ("Graphics", gpu_rows),
                           ("Memory", memory_rows), ("Storage", storage_rows), ("Display", display_rows),
                           ("Keyboard", keyboard_rows), ("Battery", battery_hw_rows),
                           ("Network and sound", device_rows), ("Software", os_rows)):
        try:
            rows = collect()
        except Exception:
            log(f"system information '{title}' failed: {traceback.format_exc().strip()}")
            rows = []
        if rows:
            sections.append((title, rows))
    return sections


def report_text(sections):
    """The report as plain text, for copying."""
    lines = []
    for title, rows in sections:
        lines.append(f"== {title} ==")
        lines += [f"{label.strip()}: {value}" for label, value in rows]
        lines.append("")
    return "\n".join(lines).strip() + "\n"


