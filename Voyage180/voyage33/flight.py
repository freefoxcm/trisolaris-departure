"""B33 uses the B32 flight path. Re-evaluate the 3D scene on a smooth clock."""

from voyage32.flight import *


def opening33(t):
    s = t * 0.9
    if not 5.20 < s < 19.65:
        return t
    # Arrive 0.18 s earlier and leave 0.32 s later. No repeated frames.
    offset = (
        0.18 * ease31(5.20, 8.42, s) - 0.50 * ease31(8.42, 12.62, s) + 0.32 * ease31(12.62, 19.65, s)
    )
    return (s + offset) / 0.9
