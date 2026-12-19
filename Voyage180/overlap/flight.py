"""Longitudinal arrivals for B2. Use the accepted 25-ship coordinates and B camera."""

from pathlib import Path
import os, sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["SHOT"] = "B"
from duet.flight import *
from duet import flight as old

# Arrival time, anchor position, relative velocity and final rendezvous.
passes = [
    ([24], 17.7, 78.0, 90.0, 43.0),
    ([11], 20.65, -298.0, 78.0, 48.5),
    ([5], 22.8, -283.0, 88.0, 51.0),
    ([6], 24.15, -625.0, 41.0, 51.0),
    ([1], 27.45, 160.0, 99.0, 48.0),
    ([13], 31.0, 130.0, 78.0, 45.0),
    ([4], 30.5, -736.0, 77.0, 57.0),
    ([3], 32.8, -702.0, 122.0, 56.0),
    ([7], 33.0, -136.0, 134.0, 59.0),
    ([16], 34.2, -86.0, 132.0, 60.0),
    ([15], 36.45, -541.0, 135.0, 62.0),
    ([22], 37.46, -985.0, 71.0, 64.0),
    ([14], 37.3, -286.0, 141.0, 64.0),
    ([21], 41.45, -968.0, 125.0, 65.0),
    ([20], 46.35, -865.0, 114.0, 65.0),
    ([19], 46.9, -761.0, 85.0, 66.0),
    ([23], 51.5, -710.0, 112.0, 68.0),
    ([10], 53.2, -921.0, 95.0, 70.0),
    ([9], 57.6, -1520.0, 59.0, 68.0),
    ([12], 55.6, -1250.0, 41.0, 69.0),
    ([18], 58.2, -1320.0, 37.0, 70.0),
    ([2], 59.55, -1600.0, 61.0, 73.0),
    ([8], 61.8, -1570.0, 72.0, 74.0),
    ([17], 63.4, -1715.0, 72.0, 75.0),
]
assert sorted(sum([a[0] for a in passes], [])) == list(range(1, 25))


def approach(t):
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


def dynamics(t):
    xyz, *fx = original.dynamics(t)
    if t < 75.0:
        xyz[hero, :, 1] = approach(t)
    return (xyz, *fx)


def pose(t):
    p = old.pose(t)
    if 19 < t < 64:

        def crest(a, b, c, d):
            return smooth(a, b, t) * (1.0 - smooth(c, d, t))

        p[0] += 102 * crest(23.6, 27.7, 28.6, 31.45) + 192 * crest(39.2, 42.0, 42.3, 45.85)
        p[2] += 110 * crest(39.65, 41.2, 41.55, 44.4)
        p[2] += 55 * crest(27.7, 30.2, 31.7, 35.8)
        p[4] -= (
            2.8 * crest(27.7, 30.2, 31.5, 35.8)
            + 2.0 * crest(23.8, 26.6, 27.9, 30.0)
            + 2.9 * crest(33.0, 35.8, 36.25, 38.7)
            + 2.1 * crest(53.8, 56.8, 57.5, 60.0)
        )
        p[5] *= (
            1.0
            - 0.08 * crest(23.6, 26.4, 28.5, 30.5)
            - 0.07 * crest(33.0, 35.7, 36.75, 39.0)
            - 0.08 * crest(54.0, 56.7, 58.0, 60.6)
        )
    return p


def cam(t):
    x, y, z, h, a, l = pose(t)
    return np.array([x, y, z]), angles(h, a), l / 36.0
