"""B43. A continuous arc around the starboard quarter of the flagship."""

import sys
from pathlib import Path

out = Path(__file__).resolve().parent
voyage = out.parent
sys.path.insert(0, str(voyage))
from voyage42 import rail as base
from voyage42.rail import prev, np, scene, ease, angles, hero, station, dynamics


def camera(s):
    e, v, f = base.camera(s)
    if not 10 < s < 52:
        return e, v, f
    arc = 19.5 * ease(10, 24, s) * (1 - ease(24, 52, s))
    a = np.radians(arc)
    c, b = np.cos(a), np.sin(a)
    turn = np.array([[c, -b, 0], [b, c, 0], [0, 0, 1.0]])
    return turn @ e, v @ turn.T, f


def at(s, dx, dy, dz):
    e, v, f = camera(s)
    return e + dx * v[0] + dy * v[2] + [0, 0, dz]


relay = at(14, -55, 0, -274)
watch = at(26, -78, 0, -212)


def place(s, xyz):
    xyz = base.place(s, xyz)
    if s < 75:
        r = ease(16, 48, s)
        w = ease(32, 68, s)
        xyz[hero, 24] = (
            (1 - r) * relay + r * xyz[hero, 24] + np.array([-490.0, -775.0, 145.0]) * 4 * r * (1 - r)
        )
        xyz[hero, 20] = (
            (1 - w) * watch + w * xyz[hero, 20] + np.array([-85.0, 0.0, 10.0]) * 4 * w * (1 - w)
        )
        xyz[hero, 19] += np.array([-570.0, -490.0, -40.0]) * (1 - ease(25, 57, s))
    return xyz
