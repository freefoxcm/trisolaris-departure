"""B13's orbit, two local moves on the way out from the hangar."""

from orbit13.flight import *
import orbit13.flight as b13
import passage.flight as head


def pose(t):
    if t >= 160:
        return b13.pose(t)
    p = head.pose(t).copy()
    u = smooth(25.65, 30.15, t) * (1.0 - smooth(31.25, 35.8, t))
    a = smooth(34.3, 38.65, t) * (1.0 - smooth(39.85, 44.6, t))
    p += np.array([-210.0, -260.0, -12.0, 7.85, 0.2, -4.85]) * u
    p += np.array([66.0, 62.0, -69.0, 1.65, -1.85, 1.35]) * a
    return p


def cam(t):
    if t >= 160:
        return b13.cam(t)
    x, y, z, h, a, l = pose(t)
    return np.array([x, y, z]), angles(h, a), l / 36.0


def dynamics(t):
    return head.dynamics(t) if t < 160 else b13.dynamics(t)
