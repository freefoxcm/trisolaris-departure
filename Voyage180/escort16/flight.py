"""B16. Reframe the starboard escort via parallax. All formation tracks are inherited."""

from refine15.flight import *
import refine15.flight as b15

# Camera coordinates in the original reference frame, heading, elevation, lens.
keys = np.array(
    [
        [24.6, *b15.pose(24.6)],
        [25.5, 423, -856, 976, -30, -15.9, 36.7],
        [26.7, 421, -1035, 856, -17, -18.5, 34.0],
        [27.75, 407, -1275, 714, -2, -20.2, 33.5],
        [28.75, 398, -1418, 606, 13.45, -21.8, 35.3],
        [29.55, 389, -1442, 572, 22.25, -19.3, 41.5],
        [30.6, 389, -1370, 566, 25.25, -18.65, 51.8],
        [31.55, 424, -1288, 539, 21.2, -17.3, 50.2],
        [32.25, 495, -1237, 478, 12.9, -16.25, 42.4],
        [33.3, 666, -1227, 346, -3.3, -16.15, 35.5],
        [34.5, 906, -1254, 211, -20.1, -16.6, 32.9],
        [35.65, 1047, -1290, 62, -30.5, -17.55, 33.8],
        [36.5, *b15.pose(36.5)],
    ],
    float,
)


def build():
    ts = np.arange(2300, 3801) * 0.01
    v = curve(keys, ts)
    for i, sec in enumerate([0.32, 0.34, 0.35, 0.41, 0.4, 0.35]):
        g = np.exp(-0.5 * (np.arange(-130, 131) / 100 / sec) ** 2)
        v[:, i] = np.convolve(v[:, i], g / g.sum(), "same")
    return v


track16 = build()


def pose(t):
    p = b15.pose(t).copy()
    if 24.6 < t < 36.5:
        f = (t - 23) * 100
        i = int(f)
        b = smooth(24.6, 25.75, t) * (1.0 - smooth(35.4, 36.5, t))
        p += b * (track16[i] + (track16[i + 1] - track16[i]) * (f - i) - p)
    return p


def cam(t):
    if t <= 24.6 or t >= 36.5:
        return b15.cam(t)
    x, y, z, h, a, l = pose(t)
    return np.array([x, y, z]), angles(h, a), l / 36.0
