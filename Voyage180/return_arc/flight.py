"""Continuous pursuit and forward quarter view. Fleet relative coordinates, metres."""

from passage.flight import *
import passage.flight as base


def rel(t):
    q = base.pose(t)
    q[1] -= base.dynamics(t)[0][hero, 0, 1]
    return q


keys = np.array(
    [
        [158, *rel(158)],
        [160, *rel(160)],
        [161, *rel(161)],
        [162, *rel(162)],
        [163, *rel(163)],
        [164, 83100, -205000, 30100, -21.1, -10.0, 34.4],
        [165, 70400, -204900, 25500, -18.5, -8.25, 33.2],
        [166, 50100, -181000, 18400, -15.0, -6.25, 31.8],
        [167, 28400, -123000, 11400, -12.0, -5.0, 30.9],
        [168, 10800, -53500, 4700, -9.5, -4.45, 28.5],
        [169, 5630, -20200, 2250, -10.2, -4.6, 26.5],
        [170, 3230, -11500, 1310, -11.0, -4.6, 24.1],
        [171, 2610, -6830, 294, -13.2, -2.65, 22.1],
        [172, 1770, -3310, 146, -18.0, -2.85, 21.3],
        [173, 1020, -1640, 185, -23.0, -4.8, 21.0],
        [174, 630, -730, 213, -31.0, -8.6, 21.2],
        [175, 528, -121, 282, -46.0, -14.3, 21.5],
        [176, 662, 338, 252, -76.0, -17.3, 22.0],
        [177, 809, 740, 169, -108.0, -12.6, 22.6],
        [178, 872, 1090, 110, -133.0, -6.6, 23.0],
        [179, 853, 1320, 95, -143.0, -4.1, 23.5],
        [180, 810, 1415, 108, -146.0, -3.6, 23.9],
        [182, 722, 1484, 135, -149.0, -4.5, 24.4],
        [185, 626, 1541, 142, -152.0, -4.45, 25.0],
        [190, 517, 1650, 114, -155.7, -3.4, 26.0],
        [194, 455, 1700, 85, -158.4, -2.7, 26.6],
        [202, 305, 1745, 90, -163.0, -2.6, 27.1],
    ],
    float,
)


def rail():
    ts = np.arange(158 * hz, 201 * hz + 1) / hz
    q = curve(keys, ts)
    for i, s in enumerate([0.24, 0.18, 0.24, 0.39, 0.46, 0.46]):
        kernel = np.exp(-0.5 * (np.arange(-2 * hz, 2 * hz + 1) / (hz * s)) ** 2)
        q[:, i] = np.convolve(q[:, i], kernel / kernel.sum(), "same")
    return q


rig = rail()


def pose(t):
    if t <= 161:
        return rel(t)
    x = (t - 158) * hz
    j = int(x)
    q = rig[j] + (x - j) * (rig[j + 1] - rig[j])
    if t >= 163:
        return q
    weight = smooth(161.0, 163.0, t)
    return weight * q + (1.0 - weight) * rel(t)


def cam(t):
    x, y, z, h, a, l = pose(t)
    return np.array([x, y, z]), angles(h, a), l / 36.0


# Close ranks have a clean central passage, the rest recede in stepped planes.
ix = np.abs(centers[:, 0]) / 4080
iz = np.abs(centers[:, 2]) / 2200
offset = -4100 * ix - 3510 * iz - 1760 * np.floor(np.maximum(ix, iz) / 2) - 1170 * (col > 0)
offset = (
    -21500.0
    - 0.245 * abs(centers[:, 0])
    - 0.25 * abs(centers[:, 2])
    + centers[:, 0] * 0.21
    - (np.floor(ix / 2) + np.floor(iz / 2)) * 920
)
offset[ring == 0] = [-0.0, -5400.0, -8100.0, -12400.0]
offset[hero] = 0
snap = base.dynamics(175.0)


def dynamics(t):
    x, *fx = base.dynamics(t) if t < 175.0 else [a.copy() for a in snap]
    x[:, :, 1] -= x[hero, 0, 1].copy()
    v = smooth(163.0, 172.0, t)
    x[:, :, 1] += (offset - x[:, 0, 1])[:, None] * v
    return x, *fx
