"""B31 camera and formation timing in seconds on screen."""

from voyage30.flight import *
import voyage30.flight as b30


def ease31(a, b, s):
    u = min(1.0, max(0.0, (s - a) / (b - a)))
    return u * u * u * (10.0 + u * (-15.0 + 6.0 * u))


def opening31(t):
    s = 0.9 * t
    if not 0 < s < 14:
        return t
    lag = -0.35 * ease31(0.15, 3.0, s)
    speed = 1.83 * ease31(2.95, 8.2, s)
    settle = -1.48 * ease31(8.3, 13.95, s)
    return (s + lag + speed + settle) / 0.9


def pulse31(s, in0, in1, out0, out1):
    return ease31(in0, in1, s) * (1.0 - ease31(out0, out1, s))


def cam(t):
    eye, v, f = b30.cam(t)
    s = 0.9 * t
    if 22.0 < s < 41.0:
        port = pulse31(s, 22.3, 27.43, 27.6, 32.48)
        lead_ship = pulse31(s, 27.6, 32.5, 32.65, 39.6)
        sky = pulse31(s, 29.35, 32.15, 32.90, 35.67)
        h = np.degrees(np.arctan2(v[2, 0], v[2, 1]))
        a = np.degrees(np.arcsin(v[2, 2]))
        # Trade angular travel for lateral camera parallax on the escort.
        eye = eye + np.array(
            [112.0 * port - 50.0 * lead_ship, -15.0 * port, -14.0 * port - 19.0 * lead_ship]
        )
        h += -9.1 * port + 3.05 * lead_ship
        a += 1.25 * sky - 0.35 * port
        v = angles(h, a)
        f += (-5.55 * port - 5.15 * sky - 1.1 * lead_ship) / 36.0
    if 163.2 < s < 170.8:
        aft = pulse31(s, 163.38, 165.42, 165.55, 168.12)
        side = pulse31(s, 164.21, 166.22, 166.57, 170.27)
        # Remain over the bow a beat longer. Keep the original pan and roll.
        eye = eye + np.array([67.0 * side, -231.0 * aft, -46.0 * aft])
        f *= 1.0 - 0.115 * side
    return eye, v, f


def dynamics(t):
    xyz, age, r, b, f = b30.dynamics(t)
    s = 0.9 * t
    if 24.0 < s < 40.0:
        xyz = xyz.copy()
        for i, start_s, full, end_s, dy in [
            (7, 25.0, 29.35, 38.9, 105.0),
            (16, 24.8, 29.28, 39.7, 107.0),
            (15, 26.5, 30.2, 36.9, 121.0),
            (22, 29.25, 32.6, 37.8, 55.0),
        ]:
            xyz[hero, i, 1] += dy * pulse31(s, start_s, full, full + 0.15, end_s)
    if 118.0 < s < 125.0:
        # A short lead on the flagship. The 24 companions leave down their own
        # lanes, recovering formation before the camera arrives at the wings.
        delay = pulse31(s, 118.0, 119.4, 121.3, 124.95)
        xyz, age, r, b, f = [arr.copy() for arr in (xyz, age, r, b, f)]
        following = b30.dynamics(t - 0.39 * delay)
        xyz[hero, 1:, 1] = following[0][hero, 1:, 1]
        # Rephase all engine clocks within the group around the first escort.
        for arr, late in zip((age, r, b, f), following[1:]):
            arr[hero, 1:] = late[hero, 1:]
        # The next nearest formation responds after the first group.
        adjacent = b30.dynamics(t - 0.16 * delay)
        for arr, late in zip((xyz, age, r, b, f), adjacent):
            arr[120] = late[120]
    return xyz, age, r, b, f
