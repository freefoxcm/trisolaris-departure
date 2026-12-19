"""Right rear tracking arc. The ship positions, ignition sequence and scale are unchanged."""

from depth.flight import *
import depth.flight as depth

arc = np.array(
    [
        [117, 5700, -14800, 1970, -16, -6, 30],
        [121, 6150, -17800, 2160, -15.2, -6.1, 29.9],
        [128, 6730, -23200, 2500, -12.35, -5.3, 29.4],
        [133, 7610, -25600, 2980, -12.1, -5.25, 30],
        [138, 10650, -29450, 3590, -14, -5.4, 30.5],
        [143, 16000, -32700, 5050, -17.6, -5.7, 30],
        [148, 26700, -35100, 7800, -21.8, -6.6, 29],
        [152, 43500, -36700, 11000, -24.6, -7.45, 29.5],
        [155, 64200, -37200, 14300, -29.4, -7.35, 33.5],
        [158, 87800, -37300, 16700, -33.8, -8.1, 39.3],
        [160, 100200, -37400, 17100, -34.95, -8.3, 42.5],
        [163, 92100, -37500, 15400, -30.35, -8.45, 40.5],
        [166, 69900, -37800, 11400, -22.45, -9.25, 36.3],
        [169, 39000, -37900, 7200, -13, -10.3, 32.3],
        [172, 14500, -38000, 3350, -4.25, -10.8, 30.5],
        [175, 2750, -38100, 1220, -0.2, -11.8, 29.7],
        [176, 2040, -38150, 1100, 0, -12, 29.5],
        [182, 2040, -38400, 1100, 0, -12.55, 29],
    ],
    float,
)


# Re-time a common clock across all squadrons so the outer ranks enter earlier.
def clock(t):
    if t <= 132.8 or t >= 176:
        return t
    x = (t - 132.8) / (176 - 132.8)
    return t + 6.9 * (x / 0.56) ** 2.8 * ((1 - x) / 0.44) ** 2.2


def dynamics(t):
    xyz, age, r, b, f = depth.dynamics(clock(t))
    if 143 < t < 174:
        # The nearest squadrons catch up along their own lanes across the reveal.
        phase = smooth(143.0, 155.0, t) * (1.0 - smooth(159.0, 174.0, t))
        y = xyz[:, 0, 1].reshape(16, 16)
        adjust = (y[:, 8:9] - y) * np.clip(col.reshape(16, 16) - 0.5, 0.0, 1.0)
        xyz[:, :, 1] += 0.785 * phase * adjust.reshape(256, 1)
    return xyz, age, r, b, f


def world(t):
    return np.array([0.0, t * 6600.0, 0.0])


def bearing(t):
    return -6.55 * ease((t - 21) / 18.0) * (1 - ease((t - 53) / 18.0))


def pose(t):
    if t <= 121:
        p = depth.pose(t)
        p[3] += bearing(t)
        return p
    if t >= 128:
        return spline(arc, t)
    u = ease((t - 121) / 7)
    return (1.0 - u) * depth.pose(t) + u * spline(arc, t)


def cam(t):
    x, y, z, h, a, l = pose(t)
    h, a = np.radians([h, a])
    f = np.array([sin(h) * cos(a), cos(h) * cos(a), sin(a)])
    r = np.array([cos(h), -sin(h), 0])
    return np.array([x, y, z]), np.stack([r, np.cross(r, f), f]), l / 36
