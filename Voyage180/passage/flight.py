"""B5. All ships keep fixed X and Z. Timing and lens are in seconds and mm."""

from expedition.flight import *
import expedition.flight as b4

# Rehouse the outer 2 x 2 groups in the wings. Never translate them sideways in shot.
centers = b4.centers.copy()


def arrange():
    half = [6, 5, 3, 2]
    old = [(u, v) for v in range(4) for u in range(4)]
    new = [(u, v) for v, n in enumerate(half) for u in range(n)]
    moved = dict(zip([(3, 2), (2, 3), (3, 3)], [(4, 0), (4, 1), (5, 0)]))
    assert set(moved.get(cell, cell) for cell in old) == set(new)
    for j in range(256):
        a, c = int(lateral[j]), int(vertical[j])
        i, k = moved.get((a // 2, c // 2), (a // 2, c // 2))
        xx, zz = 2 * i + a % 2, 2 * k + c % 2
        x = 2040 + 3700 * xx + 1170 * i + 980 * (i // 2) + 1280 * (i // 4)
        z = 1100 + 2190 * zz + 640 * k + 820 * (k // 2)
        centers[j] = [2040 + np.sign(col[j]) * x, 0, 1100 + np.sign(row[j]) * z]


arrange()
fixed = centers[:, None, :] + target[None, :, :]


def pose(t):
    p = b4.pose(t)
    if 20 < t < 28:
        p[5] *= 1.0 + 0.066 * smooth(20.0, 23.5, t) * (1.0 - smooth(23.5, 28.0, t))
    if 39 < t < 58:
        # A single lens drift across both passes. Let the bow lead the eye to the right.
        blend = smooth(39.0, 45.0, t) * (1.0 - smooth(51.0, 58.0, t))
        p[5] += blend * (32.6 - p[5])
        p[0] += blend * (49.0 * pulse(t, 49.0, 2.3) - 19.0 * pulse(t, 46.0, 1.6))
        p[1] -= blend * 35.0
        follow = 65.0 * pulse(t, 49.5, 2.85) * smooth(39.0, 45.0, t) * (1.0 - smooth(53.0, 58.0, t))
        p[2] += follow
        p[4] -= 0.017 * follow
        p[3] -= blend * (1.25 * pulse(t, 46.55, 2.45))
    if t > 124.0:
        # Controlled apparent size throughout the change from a three-quarter to aft view.
        k = np.array(
            [
                [125.0, 27.46],
                [132.0, 27.83],
                [140.0, 30.0],
                [146.0, 29.0],
                [151.0, 28.4],
                [154.0, 30.2],
                [156.0, 32.1],
                [159.0, 35.1],
                [161.0, 35.9],
                [164.0, 34.5],
                [167.0, 32.8],
                [171.0, 30.2],
                [175.0, 27.25],
                [180.0, 24.3],
                [183.0, 23.2],
            ]
        )
        focal = curve(k, np.array([t]))[0, 0]
        p[5] += smooth(134.0, 150.0, t) * (focal - p[5])
        p[4] -= 2.25 * smooth(161.0, 175.0, t)
        p[3] += 1.14 * pulse(t, 169.2, 2.0)
        p[4] += 1.22 * pulse(t, 172.0, 3.1)
    return p


def cam(t):
    x, y, z, h, a, l = pose(t)
    return np.array([x, y, z]), angles(h, a), l / 36.0


def dynamics(t):
    xyz, age, r, b, f = b4.dynamics(t)
    xyz[:, :, 0] = fixed[:, :, 0]
    xyz[:, :, 2] = fixed[:, :, 2]
    if t < 75:
        # Begin the close strategic ship earlier and overlap it with the ring ship.
        xyz[hero, 10, 1] += smooth(36.0, 45.0, t) * (
            435.0 * (1.0 - smooth(45.0, 55.0, t)) + 79.0 * (1.0 - smooth(49.0, 65.0, t))
        )
        xyz[hero, 23, 1] += 135.0 * smooth(41.0, 47.0, t) * (1.0 - smooth(47.0, 62.0, t))
        xyz[hero, 20, 1] -= 53.0 * smooth(42.0, 46.0, t) * (1.0 - smooth(47.0, 55.0, t))
        xyz[hero, 15, 1] += 67.0 * smooth(31.0, 35.0, t) * (1.0 - smooth(36.0, 43.0, t))
        xyz[hero, 22, 1] -= 49.0 * smooth(34.0, 37.0, t) * (1.0 - smooth(38.0, 43.0, t))
    if 88 < t < 149:
        # Replace deep, dark slots between the middle files with earlier arrivals.
        distance = np.maximum(0.0, -xyz[:, 0, 1])
        advance = smooth(88.0, 115.0, t) * (1.0 - smooth(126.0, 149.0, t))
        xyz[:, :, 1] += (
            advance * np.minimum(0.24 * distance, 8650.0)[:, None] * smooth(0.5, 2.0, ring)[:, None]
        )
    if t > 141.0:
        # Continue the depth slope from the inside of the wing, without crossing columns.
        wing = np.abs(centers[:, 0] - 2040.0) > 35000.0
        edge = np.where(col > 0, 15, 0) + 16 * np.argmin(
            abs(centers[:, 2, None] - centers[None, 7::16, 2]), axis=1
        )
        inside = edge - np.sign(col).astype(int)
        y = xyz[:, 0, 1].copy()
        dx = (centers[:, 0] - centers[edge, 0]) / (centers[edge, 0] - centers[inside, 0])
        extended = y[edge] + dx * (y[edge] - y[inside]) * smooth(148.0, 160.0, t) * 0.94
        extended -= np.abs(dx) * 2350.0 * (1.0 - smooth(148.0, 158.0, t))
        xyz[wing, :, 1] += (extended - y)[wing, None] * smooth(141.0, 150.5, t)
    if t >= 127.0:
        # Single charge signal visible in all lanes. The actual burns remain staggered.
        signal = smooth(128.4 + ring[:, None] * 0.45, 130.65 + ring[:, None] * 0.45, t)
        r = np.maximum(r, (0.39 * signal) * (1.0 - smooth(-0.22, 0.2, age)))
    return xyz, age, r, b, f
