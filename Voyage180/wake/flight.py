"""Eclipse camera and launch cues with the outer squadrons trailing the vanguard."""

from eclipse.flight import *
from eclipse import flight as prev


def dynamics(t):
    xyz, age, r, b, f = prev.dynamics(t)
    phase = smooth(142.0, 156.0, t) * (1.0 - smooth(164.0, 178.0, t))
    if phase > 0:
        # Full 30-ship flights share a displacement, with the lead file advancing first.
        offset = np.where(col < 0, 3540.0, 1450.0) * lateral + 1530.0 * vertical
        offset += np.where(col < 0, 5200.0, 2100.0) * (lateral >= 4) + 3950.0 * (vertical >= 4)
        offset -= smooth(0.5, 4.5, col) * smooth(-1.0, 6.0, row) * 11800.0
        xyz[:, :, 1] += phase * (17600.0 - offset[:, None])
    return xyz, age, r, b, f


def pose(t):
    p = prev.pose(t)
    phase = smooth(143.0, 158.0, t) * (1.0 - smooth(162.0, 174.0, t))
    p[0] -= phase * 14500.0
    lift = smooth(144.0, 160.0, t) * (1.0 - smooth(161.0, 176.0, t))
    p[2] += 14100.0 * lift
    p[4] += (
        phase * 1.24 - 4.60 * lift - 2.12 * smooth(147.0, 153.0, t) * (1.0 - smooth(153.0, 160.0, t))
    )
    p[5] *= 1.0 - 0.035 * phase - 0.046 * smooth(146.0, 153.0, t) * (1.0 - smooth(154.0, 159.0, t))
    return p


def cam(t):
    x, y, z, h, a, l = pose(t)
    h, a = np.radians([h, a])
    f = np.array([sin(h) * cos(a), cos(h) * cos(a), sin(a)])
    r = np.array([cos(h), -sin(h), 0])
    return np.array([x, y, z]), np.stack([r, np.cross(r, f), f]), l / 36
