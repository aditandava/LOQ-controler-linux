"""Everything the build writes."""
from .join import join_parts
from .paths import EXEC, ROOT


def rgb_installer():
    template = join_parts("plugins/rgb/installer")
    rules = (ROOT / "plugins/rgb/70-ite-kbd.rules").read_text()
    plugin = (ROOT / "plugins/rgb/rgb.py").read_text()
    return template.replace("@@RULES@@\n", rules).replace("@@PLUGIN@@\n", plugin)


def targets():
    """(output path, text producer, file mode). Order matters: rgb.py before loq_rgb.sh."""
    return [
        ("src/loq-center", lambda: join_parts("app"), EXEC),
        ("src/loq-center-helper", lambda: join_parts("helper"), EXEC),
        ("src/dev.loqcenter.policy", lambda: (ROOT / "assets/dev.loqcenter.policy").read_text(), 0o644),
        ("src/loq-center.dcol", lambda: (ROOT / "assets/loq-center.dcol").read_text(), 0o644),
        ("plugins/rgb/rgb.py", lambda: join_parts("plugins/rgb/parts"), 0o644),
        ("loq_controller_install.sh", lambda: join_parts("installer"), EXEC),
        ("loq_rgb.sh", rgb_installer, EXEC),
    ]
