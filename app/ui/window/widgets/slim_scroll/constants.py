# ------------------------------------------------------------ slim animated scrollbar
# Replaces the classic scrollbar on every tab. The page scrolls as before (wheel, touchpad,
# keys, Tab focus); this draws a thin thumb on the right that fades in while you scroll,
# grows under the pointer, can be dragged, and glides when you click the track.
# In this folder: sizes (here), maths.py, widget.py (the class) and its animation, page
# following, pointer and drawing parts.

SCROLL_STRIP = 14        # width of the strip that catches the pointer (px)
SCROLL_REST = 4.0        # thumb width at rest (px)
SCROLL_HOVER = 8.0       # thumb width under the pointer or while dragging (px)
SCROLL_INSET = 3         # gap between the thumb and the window edge (px)
SCROLL_MARGIN = 6        # gap above and below the track (px)
SCROLL_MIN_THUMB = 36    # shortest thumb (px)
SCROLL_IDLE_MS = 900     # how long it stays visible after the last scroll
SCROLL_FADE_SECONDS = 0.22
SCROLL_GROW_SECONDS = 0.16
SCROLL_GLIDE_SECONDS = 0.28


