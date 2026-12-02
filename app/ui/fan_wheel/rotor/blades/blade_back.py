# -------------------------------------------------------------------- fan rotor: blades

def blade_back(first, middle, last):
    """The circle through three points: its centre, radius, the angles of the first and
    last point, and whether the way over the middle point runs with rising angles."""
    (ax, ay), (bx, by), (cx, cy) = first, middle, last
    twice = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    squares = (ax * ax + ay * ay, bx * bx + by * by, cx * cx + cy * cy)
    x = (squares[0] * (by - cy) + squares[1] * (cy - ay) + squares[2] * (ay - by)) / twice
    y = (squares[0] * (cx - bx) + squares[1] * (ax - cx) + squares[2] * (bx - ax)) / twice
    start, over, end = (math.atan2(py - y, px - x) for px, py in (first, middle, last))
    rising = (over - start) % (2 * math.pi) < (end - start) % (2 * math.pi)
    return x, y, math.hypot(ax - x, ay - y), start, end, rising


