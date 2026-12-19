"""B3: keep B2 traffic timing and adjust the rig in the coasting frame."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from overlap.flight import *
import overlap.flight as b2

# seconds, z, pitch, focal length
knots = np.array(
    [
        [7, 136, -15.6, 36.2],
        [9, 159, -15.1, 35.1],
        [11, 199, -13.9, 34],
        [14, 419, -11.9, 31.2],
        [17.8, 754, -11.25, 28.9],
        [21, 956, -12.2, 31.4],
        [23.85, 1037, -13.7, 34.4],
        [26, 978, -15.2, 32.2],
        [30.5, 549, -16.9, 31.6],
        [32, 462, -16.95, 31.5],
        [36, 45, -17.15, 30.8],
        [38.45, -196, -17.3, 32.7],
        [42, -25, -15.45, 31.9],
        [46, -7, -13.5, 31.3],
        [51.8, 105, -11.8, 30.65],
        [54, 56, -12.3, 30.25],
        [58, -262, -16.2, 30.45],
        [61.05, -403, -17.25, 31.95],
        [64, -279, -16.5, 30.6],
        [68, 66, -15.2, 26.7],
        [71, 323, -14.3, 24.4],
        [74, 469, -13.6, 23.3],
        [76, 498, -13.5, 23.1],
        [80, 524, -13.3, 23.0],
    ],
    float,
)


def rig_table():
    ts = np.arange(-3 * hz, 80 * hz + 1) / hz
    key = curve(knots, ts)
    src = np.stack([b2.pose(t) for t in ts[::4]])

    def blur(a, seconds):
        q = np.arange(-3 * hz, 3 * hz + 1) / (hz * seconds)
        w = np.exp(-q * q * 0.5)
        return np.convolve(a, w / w.sum(), "same")

    p = np.array([np.interp(ts, ts[::4], a) for a in src.T]).T
    for i, s in ((0, 0.69), (3, 1.32)):
        p[:, i] = blur(p[:, i], s)
    for i, j, s in [(0, 2, 0.72), (1, 4, 1.1), (2, 5, 0.95)]:
        p[:, j] = blur(key[:, i], s)
    return p[3 * hz :]


rig = rig_table()


def pose(t):
    if t <= 8 or t >= 76:
        return b2.pose(t)
    x = t * hz
    j = int(x)
    p = rig[j] + (rig[j + 1] - rig[j]) * (x - j)
    w = smooth(8.0, 12.0, t) * (1.0 - smooth(71.0, 76.0, t))
    # Add distance along the dolly for the low foreground passes.
    for at, amount, width in [(29.8, 43, 1.8), (37.8, 45, 1.55), (59.6, 98, 3.05)]:
        p[1] -= amount * np.exp(-0.5 * ((t - at) / width) ** 2)
    return b2.pose(t) * (1.0 - w) + p * w


def cam(t):
    x, y, z, h, a, l = pose(t)
    return np.array([x, y, z]), angles(h, a), l / 36.0
