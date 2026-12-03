# ------------------------------------------------------- VRAM picture: the memory matrix
VRAM_SEGMENTS = 24                 # pieces of the percentage ring
VRAM_COLS = VRAM_ROWS = 9          # memory cells, inside a round window
VRAM_PITCH, VRAM_CELL = 10.4, 7.4  # distance between cells, and the size of one cell


def vram_hash(number):
    """The same 0 to under 1 number every time for `number`: cells that blink without chance."""
    return ((number * 2654435761) & 0xFFFFFFFF) % 1000 / 1000.0


def vram_cell_path(cr, x, y, size=VRAM_CELL, radius=1.9):
    """Adds one rounded cell to the current path, so many cells can be filled in one go."""
    cr.new_sub_path()
    cr.arc(x + size - radius, y + radius, radius, -math.pi / 2, 0)
    cr.arc(x + size - radius, y + size - radius, radius, 0, math.pi / 2)
    cr.arc(x + radius, y + size - radius, radius, math.pi / 2, math.pi)
    cr.arc(x + radius, y + radius, radius, math.pi, 3 * math.pi / 2)
    cr.close_path()
