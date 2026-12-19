"""R11 B4. Formation frame in metres, times in seconds."""

from steady.flight import *
import steady.flight as b3

centers = b3.centers.copy()
centers[:, 2] += 370 * lateral
fixed = centers[:, None, :] + target[None, :, :]


# Rail moves in an inertial frame. Change the dolly speed, never the time of an arrival.
def pulse(t, mid, width):
    return np.exp(-0.5 * ((t - mid) / width) ** 2)


def pose(t):
    p = b3.pose(t)
    if t < 17:
        deck = smooth(2.3, 7.6, t) * (1.0 - smooth(7.5, 13.8, t))
        p[:3] += deck * np.array([-10.0, -24.0, -9.0])
        p[3] -= 4.9 * smooth(2.0, 10.0, t) * (1.0 - smooth(10.0, 16.8, t))
        p[4] += 1.6 * deck
        p[5] += 3.2 * deck
    if 12 < t < 68:
        w = smooth(12.0, 15.0, t) * (1.0 - smooth(63.0, 68.0, t))
        p[5] *= 1.0 + w * sum(
            a * pulse(t, m, s)
            for m, s, a in [
                (18, 1.9, 0.075),
                (23.65, 1.7, 0.10),
                (30.7, 1.9, 0.062),
                (39.3, 2.45, 0.24),
                (45.25, 1.8, 0.15),
                (52.6, 2.3, 0.09),
                (61.4, 2, 0.04),
            ]
        )
        p[0] += w * (-56 * pulse(t, 39.2, 2.15) - 53 * pulse(t, 45.2, 1.92))
        p[1] += w * (58 * pulse(t, 39.0, 2.1) + 70 * pulse(t, 45.0, 1.9))
    if t >= 65:
        # Let the horizon hold through the last line, then track past the next files.
        p[3] -= 1.1 * smooth(65.0, 76.0, t) * (1.0 - smooth(79.8, 94.0, t))
        p[5] *= 1.0 - 0.076 * smooth(67.0, 77.0, t) * (1.0 - smooth(80.0, 94.0, t))
        u = smooth(81.0, 105.0, t) * (1.0 - smooth(105.0, 126.0, t))
        p[0] += 880 * u
        p[1] -= 2010 * u + 23700 * smooth(97.0, 132.0, t)
        p[2] += 470 * u + 2900 * smooth(101.0, 132.0, t) * (1.0 - smooth(137.0, 153.0, t))
        p[0] += 7350 * smooth(104.0, 131.0, t) * (1.0 - smooth(134.0, 153.0, t))
        p[5] *= 1.0 - 0.114 * smooth(97.0, 115.0, t) * (1.0 - smooth(125.0, 139.0, t))
        p[3] -= 1.75 * u
        # Keep the same broadside silhouette as the early take despite the longer rail.
        p[0] += 14600 * smooth(137.0, 158.0, t) * (1.0 - smooth(160.0, 174.0, t))
        p[2] += 4050 * smooth(139.0, 155.0, t) * (1.0 - smooth(162.0, 174.0, t))
        p[4] += 1.45 * smooth(140.0, 152.0, t) * (1.0 - smooth(156.0, 167.0, t))
        p[5] *= 1.0 + 0.093 * smooth(143.0, 157.0, t) * (1.0 - smooth(162.0, 174.0, t))
        p[3] += 4.8 * pulse(t, 157.0, 4.4) + 2.75 * pulse(t, 166.0, 3.2)
        p[3] += -2.65 * pulse(t, 153.8, 2.6) + 3.35 * pulse(t, 163.0, 3.3)
        p[4] -= 2.1 * pulse(t, 157.0, 3.7)
        p[4] += 1.12 * pulse(t, 161.7, 3.4)
        p[5] *= 1.0 + 0.14 * pulse(t, 160.0, 5.0)
    return p


def cam(t):
    x, y, z, h, a, l = pose(t)
    return np.array([x, y, z]), angles(h, a), l / 36.0


def cue(t):
    return t - 0.80 * smooth(122.0, 130.0, t) * (1.0 - smooth(134.0, 142.0, t))


def dynamics(t):
    xyz, age, r, b, f = b3.dynamics(cue(t))
    xyz[:, :, 2] = fixed[:, :, 2]
    if t < 75:
        # Five parallel flybys. Keep rendezvous times, vary longitudinal pass speed.
        for idx, at, delta, width in [
            (6, 24.0, 60.0, 1.45),
            (4, 30.45, 25.0, 1.7),
            (15, 36.6, 40.0, 1.5),
            (22, 38.1, 48.0, 1.4),
            (10, 53.0, -50.0, 2.45),
        ]:
            xyz[hero, idx, 1] += delta * (t - at) * pulse(t, at, width) * (1.0 - smooth(63.0, 72.0, t))
    if 78 < t < 147:
        # Earlier joining of the inner ranks, more space before the outer wings.
        arrival = smooth(78.0, 102.0, t) * (1.0 - smooth(111.0, 129.0, t))
        xyz[:, :, 1] += arrival * np.minimum(3100.0, np.maximum(0.0, -xyz[:, 0:1, 1]) * 0.32)
        xyz[:, :, 1] += (
            smooth(97.0, 124.0, t)
            * (1.0 - smooth(132.0, 147.0, t))
            * np.minimum(11100.0, lag[:, None] * 0.38)
        )
    if t > 148.0:
        # Outer columns gradually match the front rank. All 25 ships share a shift.
        y = xyz[:, 0, 1].copy()
        mid = np.mean(y[ring == 0])
        goal = mid - 510 * lateral - 245 * vertical
        # A shallow echelon photographed obliquely, easing into columns by the title.
        side = 0.71 * (centers[:, 0] - 2040.0) - 0.28 * (centers[:, 2] - 1100.0)
        diagonal = mid - 27700.0 + side
        w = smooth(148.0, 161.0, t)
        finish = smooth(159.0, 172.0, t)
        desired = diagonal * (1.0 - finish) + goal * finish
        xyz[:, :, 1] += (desired - y)[:, None] * w
    return xyz, age, r, b, f
