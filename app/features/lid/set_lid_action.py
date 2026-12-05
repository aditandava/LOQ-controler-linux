LID_WARNINGS = {
    "poweroff": ("Power off when the lid closes?",
                 "The laptop shuts down completely {where}. Anything unsaved in open programs is lost."),
    "ignore": ("Keep running with the lid closed?",
               "The laptop stays on with the screen shut {where}. Do not put it in a bag like this: it can overheat."),
}


def set_lid_action(source, action):
    helper("lid", source, action)
    return f"{LID_WHERE[source]}: {LID_LABELS[action]}"
