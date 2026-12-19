"""Camera in flagship coordinates. All times in the track below are screen seconds."""

from escort16.flight import *
import escort16.flight as b16

keys18 = np.array(
    [
        [134.0, 36000, -144000, 16300, 29.0],
        [136.0, 42000, -157000, 19600, 28.4],
        [138.0, 53300, -166000, 24900, 29.65],
        [139.5, 59600, -177500, 27000, 30.5],
        [141.0, 58400, -212000, 25900, 31.2],
        [142.0, 58000, -266000, 24100, 31.4],
        [143.0, 57600, -331000, 22500, 31.4],
        [143.55, 57200, -353500, 22100, 31.4],
        [144.0, 56800, -357600, 21900, 31.4],
        [144.35, 56300, -354600, 21700, 31.4],
        [145.0, 55000, -345500, 21300, 31.4],
        [146.0, 51500, -325000, 20300, 31.4],
        [147.0, 46500, -297000, 18600, 31.4],
        [148.0, 40600, -257000, 16400, 31.4],
        [149.0, 33800, -209000, 13500, 31.4],
        [150.0, 25300, -142000, 10300, 31.0],
        [150.5, 20100, -107800, 8100, 30.3],
        [151.0, 13900, -67500, 5970, 29.1],
        [151.5, 8660, -38940, 3668, 27.86],
        [152.0, 6180, -22865, 2513, 26.4],
        [153.0, 4358, -15776, 1749, 21.9],
    ],
    float,
)


def make18():
    a = curve(keys18, np.arange(13400, 15301) * 0.01)
    x = np.arange(-80, 81)
    for i, sigma in enumerate([0.35, 0.235, 0.32, 0.33]):
        k = np.exp(-0.5 * (x / (sigma * 100.0)) ** 2)
        a[:, i] = np.convolve(a[:, i], k / k.sum(), "same")
    return a


route = make18()


def easing(a, b, s):
    u = min(1.0, max(0.0, (s - a) / (b - a)))
    return u**3 * (10 + u * (-15 + 6 * u))


def pose(t):
    p = b16.pose(t).copy()
    s = 0.9 * t
    if s <= 135 or s >= 151.55:
        return p
    m = easing(135.0, 139.75, s) * (1 - easing(150.0, 151.55, s))
    r = (s - 134) * 100
    i = int(r)
    k = route[i] + (r - i) * (route[i + 1] - route[i])
    # One increasing closing rate up to the hand-off to the close pass.
    xsec = s - 144.1
    if 143.65 < s < 151.1:
        distance = 357000.0 - 12000.0 * xsec - 2000.0 * xsec**2 - 345.0 * xsec**3
        mix = easing(143.65, 144.15, s) * (1 - easing(150.40, 151.10, s))
        k[1] += mix * (-distance - k[1])
    x = dynamics(t)[0][:, 0]
    # Stay just outside the approach corridor, then cut across toward it.
    k[0] += 8050.0 * easing(147.65, 150.12, s)
    k[1] += x[hero, 1]
    p[[0, 1, 2, 5]] += m * (k - p[[0, 1, 2, 5]])
    # Hold the central mass of the 256 formations at one screen position.
    # Transition from the projected whole to the ship at the mouth of the lane.
    v = x - p[:3]
    look = p[3:5].copy()
    f = p[5] * 1280 / 36.0
    shift = 19.0 - 14.0 * easing(140.0, 145.0, s) - 5.0 * easing(148.0, 150.0, s)
    for j in range(3):
        q = v @ angles(*look).T
        uv = f * q[:, :2] / np.maximum(q[:, 2:], 500.0)
        y = uv.mean(axis=0)
        y[0] -= (42.0 * (1.0 - easing(137.0, 144.5, s)) + 6.0) * (1.0 - easing(148.0, 150.0, s))
        y += (uv[hero] - y) * easing(148.0, 151.0, s)
        look += np.degrees(np.arctan((y - [0.0, shift]) / f))
    p[3:5] += m * (look - p[3:5])
    # Balance the projected light centroid as the long left-side exhaust fades.
    px = (
        53.0
        - 14.0 * easing(139.0, 144.0, s)
        - 16.0 * easing(143.0, 146.0, s)
        + 6.0 * easing(147.6, 149.85, s)
    )
    px *= easing(135.1, 138.6, s) * (1.0 - easing(150.0, 151.55, s))
    p[3] -= np.degrees(np.arctan(px / f))
    p[3] -= 3.8 * easing(149.23, 150.57, s) * (1.0 - easing(150.57, 151.55, s))
    return p


def bank18(t):
    s = 0.9 * t
    old = b16.b13.sample(t)[6]
    if s <= 149.25 or s >= 154.28:
        return old
    # Lead the first B13 bank, allowing a single left-hand arc into the passage.
    arc = (
        -22.0 * easing(149.25, 151.65, s)
        - 14.0 * easing(150.75, 153.45, s)
        - 26.0 * easing(152.28, 154.32, s)
    )
    return arc + (old - arc) * easing(153.6, 154.28, s)


def cam(t):
    s = t * 0.9
    if s <= 135.0 or s >= 154.28:
        return b16.cam(t)
    x, y, z, h, a, l = pose(t)
    v = angles(h, a)
    if s > 149.25:
        angle = np.radians(bank18(t))
        c, b = np.cos(angle), np.sin(angle)
        v[:2] = np.array([[c, -b], [b, c]]) @ v[:2]
    return np.array([x, y, z]), v, l / 36.0
