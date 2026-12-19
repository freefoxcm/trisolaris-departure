"""B42, film seconds. Continuous world-space rail leading into the B41 burn."""

from pathlib import Path
import sys
import numpy as np

out = Path(__file__).resolve().parent
voyage = out.parent
prev = voyage / "B41-voice/home-light"
sys.path[:0] = [str(prev), str(voyage)]
from cueclock import scene
from voyage34.flight import cam, angles, hero, dynamics


def ease(a, b, t):
    u = np.clip((t - a) / (b - a), 0.0, 1.0)
    return u**3 * (10 + u * (6 * u - 15))


def filtered(keys, sigma):
    # Gaussian B-spline approximation. The samples are well above the shutter rate.
    a = np.array(keys, float)
    t = np.arange(-1200, 12001) * 0.01
    g = np.arange(-int(450 * sigma), int(450 * sigma) + 1) * 0.01
    w = np.exp(-0.5 * (g / sigma) ** 2)
    w /= w.sum()
    x = np.array([np.convolve(np.interp(t, a[:, 0], c), w, "same") for c in a.T[1:]]).T

    def at(s):
        k = 1200 + s * 100
        i = int(k)
        return x[i] + (k - i) * (x[i + 1] - x[i])

    return at


# Start just above the running lights. No tracking targets or bank.
close = filtered(
    [
        [-2, 394.3, 186.1, 105.9],
        [1, 395.1, 185, 106.25],
        [2, 398, 180, 107.2],
        [3, 404, 166, 109.4],
        [4, 412, 137, 113.5],
        [5, 424, 87, 123],
        [6, 442, 16, 143],
        [7, 463, -66, 171],
        [8, 488, -151, 204],
        [10, 532, -322, 267],
        [12, 595, -519, 326],
        [15, 693, -800, 388],
        [18, 809, -1060, 433],
        [22, 938, -1330, 477],
        [26, 1039, -1550, 516],
    ],
    0.63,
)
orient = filtered(
    [
        [-2, -34, -22, 32],
        [1, -34, -22, 32],
        [5, -34, -17, 32],
        [9, -34, -14.5, 32],
        [16, -34, -13.4, 32],
        [25, -34, -13.2, 32],
        [35, -33.5, -13, 30.8],
        [45, -33.2, -12.7, 28.4],
        [52, -32.9, -12.2, 25.8],
        [60, -30.1, -11.5, 25.8],
        [70, -24.5, -9.7, 25.8],
        [82, -22, -7.9, 25.8],
        [95, -19.7, -6.82, 25.8],
        [108, -15.4, -6.55, 25.8],
        [120, -11, -6.55, 25.8],
    ],
    1.75,
)
# Set depth and the flagship's projected centre in the wides.
wide = filtered(
    [
        [0, 220, 0.21, 0.01],
        [10, 671, 0.16, 0.08],
        [15, 1110, 0.401, 0.288],
        [20, 1490, 0.498, 0.376],
        [26, 1910, 0.548, 0.452],
        [34, 2380, 0.575, 0.507],
        [43, 2970, 0.59, 0.546],
        [52, 3770, 0.61, 0.57],
        [58, 4490, 0.59, 0.564],
        [63, 5700, 0.55, 0.55],
        [70, 8380, 0.531, 0.525],
        [77, 12580, 0.52, 0.512],
        [85, 17600, 0.51, 0.506],
        [94, 23900, 0.50, 0.501],
        [101, 29500, 0.49, 0.50],
        [106, 34300, 0.482, 0.504],
        [110, 39600, 0.464, 0.517],
        [120, 57200, 0.434, 0.53],
    ],
    2.25,
)


def camera(s):
    h, a, mm = orient(s)
    v = angles(h, a)
    f = mm / 36
    d, x, y = wide(s)
    e = -d * (v[2] + (x - 0.5) * v[0] / f + (y - 0.5) * v[1] * 9 / (16 * f))
    if s < 22:
        e = close(s) + (e - close(s)) * ease(12, 22, s)
    if s > 95:
        old, ov, of = cam(scene(s) / 0.9)
        k = ease(95, 107.95, s)
        e += k * (old - e)
        h += k * (np.degrees(np.arctan2(*ov[2, :2])) - h)
        a += k * (np.degrees(np.arcsin(ov[2, 2])) - a)
        v = angles(h, a)
        f += k * (of - f)
    return e, v, f


station = dynamics(108 / 0.9)[0][hero].copy()


def place(s, xyz):
    if s < 86:
        xyz = xyz.copy()
        xyz[hero] = station
        # Fan the flanking ships out below the flight deck until the fleet forms.
        k = 1 - ease(37, 86, s)
        for i, offset in [
            (23, (-225, -300, -365)),
            (10, (135, 105, -185)),
            (19, (-60, 0, 80)),
            (13, (0, 0, 170)),
            (1, (0, 0, 130)),
            (4, (0, 0, 130)),
            (3, (0, 0, 170)),
            (24, (0, 0, 225)),
        ]:
            xyz[hero, i] += k * np.array(offset)
    return xyz
