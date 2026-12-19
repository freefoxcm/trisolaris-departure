"""Two continuous camera paths on the Tier25 geometry. All distances in metres."""

from tier25.flight import *
import tier25.flight as original
import os

variant = os.environ.get("SHOT", "A")
assert variant in ("A", "B")


def curve(keys, ts):
    # Cubic Hermite interpolation followed by a short symmetric smoothing kernel.
    dt = np.diff(keys[:, 0])
    slope = np.diff(keys[:, 1:], axis=0) / dt[:, None]
    d = np.zeros_like(keys[:, 1:])
    d[0] = slope[0]
    d[-1] = slope[-1]
    frac = dt[1:] / (dt[:-1] + dt[1:])
    d[1:-1] = slope[:-1] * frac[:, None] + slope[1:] * (1 - frac[:, None])
    for j in range(1, len(keys) - 1):
        a, b = slope[j - 1 : j + 1]
        d[j] = np.where(
            a * b > 0, np.sign(d[j]) * np.minimum(abs(d[j]), 1.7 * np.minimum(abs(a), abs(b))), 0.0
        )
    i = (np.searchsorted(keys[:, 0], ts) - 1).clip(0, len(dt) - 1)
    u = ((ts - keys[i, 0]) / dt[i])[:, None]
    s = u * u * (3 - 2 * u)
    return (
        keys[i, 1:] * (1 - s)
        + keys[i + 1, 1:] * s
        + dt[i, None] * u * (1 - u) * ((1 - u) * d[i] - u * d[i + 1])
    )


def angles(yaw, pitch):
    h, a = np.radians([yaw, pitch])
    f = np.array([sin(h) * cos(a), cos(h) * cos(a), sin(a)])
    r = np.array([cos(h), -sin(h), 0])
    return np.stack([r, np.cross(r, f), f])


# Each shot is keyed in the flagship's reference frame, yaw / pitch / lens.
A = [
    [0, 336, 2548, 991, -44, -12, 37],
    [3, 367, 2491, 1013, -39, -14, 37],
    [5.8, 390, 2413, 1021, -37, -15, 35],
    [8.7, 350, 1400, 949, -35, -17, 27],
    [11.6, 438, 970, 821, -36, -15, 26],
    [14.3, 465, 795, 743, -36, -12, 27],
    [16.5, 467, 760, 548, -35, -14, 27],
    [19.4, 645, 1105, -67, -34, -20, 33],
    [21.7, 737, 1518, -257, -33, -21, 36],
    [23.8, 797, 1467, -290, -36, -19, 37],
    [26.5, 907, 1000, 161, -37, -16, 31],
    [28.6, 912, 940, 460, -37, -17, 32],
    [31.7, 1005, 814, 530, -38, -18, 37],
    [34, 1005, 510, 505, -40, -17, 32],
    [37, 778, -153, 348, -45, -19, 30],
    [40, 797, -515, 380, -42, -18, 30],
    [43.5, 1160, -753, 235, -35, -17, 32],
    [46.6, 1400, -809, 142, -34, -16, 34],
    [49, 1650, -680, 43, -31, -14, 31],
    [51.5, 1910, -623, -80, -29, -14, 31],
    [54.5, 2010, -752, -107, -35, -13, 32],
    [57.7, 1780, -1540, -326, -39, -16, 27],
    [60.6, 1430, -1730, -457, -37, -18, 35],
    [62.9, 1340, -1840, -455, -35, -17, 35],
    [65.3, 1380, -2220, -254, -35, -14, 30],
    [69, 1390, -2720, 174, -32, -15, 26],
    [73, 1326, -3140, 441, -31, -14, 23.6],
    [76, *original.pose(76)],
    [80, *original.pose(80)],
]
B = [
    [7, *original.pose(7)],
    [10, *original.pose(10)],
    [12, *original.pose(12)],
    [14.5, 548, -338, 468, -34, -10, 31],
    [17, 428, -576, 726, -34, -10, 28],
    [19, 432, -649, 808, -32, -11, 28],
    [22.3, 367, -763, 1008, -34, -13, 35],
    [24.5, 384, -794, 1026, -34, -14, 37],
    [26.2, 409, -843, 1002, -34, -14, 33],
    [29.7, 895, -1135, 496, -32, -16, 32],
    [32.5, 994, -1202, 520, -32, -16, 35],
    [34.8, 1053, -1268, 318, -32, -9, 30],
    [37.8, 1076, -1384, -225, -32, -15, 30],
    [40, 1107, -1423, -288, -33, -17, 37],
    [42.3, 1505, -1490, -30, -34, -14, 32],
    [45.5, 1890, -1654, -45, -29, -12, 31],
    [48.2, 1940, -1745, -31, -30, -13, 31],
    [51.2, 1615, -1920, 225, -32, -16, 30],
    [54, 1412, -2010, 249, -33, -16, 33],
    [56.1, 1340, -2073, 108, -32, -14, 30],
    [60.2, 1310, -2212, -471, -33, -17, 33],
    [63, 1385, -2320, -440, -33, -17, 33],
    [66, 1430, -2523, -168, -33, -14, 29],
    [71, 1360, -2980, 375, -32, -14, 24],
    [75, *original.pose(75)],
    [80, *original.pose(80)],
]


def approach(t):
    # At the close pass a vessel has a prescribed longitudinal position and speed.
    # Before the pass it catches up; after, a cubic brings it to matching speed.
    y = target[:, 1].copy()
    for ids, when, at, speed, finish in passes:
        dt = t - when
        if t >= finish:
            continue
        if dt < 0:
            y[ids] = at + speed * dt - 5.2 * dt**2
        else:
            u = dt / (finish - when)
            y[ids] = at + (y[ids] - at) * (u * u * (3 - 2 * u)) + speed * dt * (1 - u) ** 2
    return y


passes = [
    ([24], 17.7, 78.0, 90.0, 43.0),
    ([6], 24.1, -625.0, 43.0, 51.0),
    ([11], 25.2, -565.0, 72.0, 52.0),
    ([5], 26.2, -420.0, 80.0, 52.0),
    ([4], 31.15, -807.0, 87.0, 57.0),
    ([1], 32.7, -530.0, 125.0, 56.0),
    ([13, 3], 33.7, -880.0, 119.0, 57.0),
    ([22], 38.08, -1055.0, 77.0, 63.0),
    ([15, 16], 40.1, -960.0, 122.0, 64.0),
    ([7, 14, 21], 41.7, -1010.0, 134.0, 65.0),
    ([20], 47.25, -990.0, 111.0, 65.0),
    ([19], 47.8, -800.0, 87.0, 66.0),
    ([23], 52.6, -693.0, 105.0, 69.0),
    ([10], 53.7, -947.0, 108.0, 70.0),
    ([2], 59.9, -1660.0, 63.0, 73.0),
    ([18], 61.7, -1480.0, 64.0, 74.0),
    ([12, 9], 63.0, -1660.0, 79.0, 74.5),
    ([8, 17], 64.0, -1690.0, 67.0, 75.0),
]
assert sorted(sum([a[0] for a in passes], [])) == list(range(1, 25))


def dynamics(t):
    xyz, *fx = original.dynamics(t)
    if variant == "B" and t < 75.0:
        xyz[hero, :, 1] = approach(t)
    return (xyz, *fx)


hz = 96


def build(keys):
    ts = np.arange(-3 * hz, 83 * hz + 1) / hz
    data = curve(np.array(keys, float), ts)
    sig = 0.56 * hz
    win = np.exp(-0.5 * (np.arange(-2 * hz, 2 * hz + 1) / sig) ** 2)
    return np.stack([np.convolve(c, win / win.sum(), "same") for c in data.T], axis=1)[3 * hz :]


rail = build(A if variant == "A" else B)


def pose(t):
    if t >= 76 or (variant == "B" and t <= 9):
        return original.pose(t)
    x = max(0.0, t * hz)
    j = int(x)
    p = rail[j] + (x - j) * (rail[j + 1] - rail[j])
    weight = (1.0 - smooth(70.0, 76.0, t)) * (smooth(9.0, 12.0, t) if variant == "B" else 1.0)
    return p * weight + (1.0 - weight) * original.pose(t)


def cam(t):
    x, y, z, h, a, l = pose(t)
    return np.array([x, y, z]), angles(h, a), l / 36.0
