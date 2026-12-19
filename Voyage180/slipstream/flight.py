"""Retain the B8 flight corridor. Steepen only the rolls between bank extrema."""

from bank.flight import *
import bank.flight as b8

turns = np.array([168.6, 171.38, 173.63, 177.65, 181.06, 185.08])


def sample(t):
    s = b8.sample(t)
    if turns[0] < t < turns[-1]:
        i = int(np.searchsorted(turns, t)) - 1
        a, b = turns[i : i + 2]
        u = (t - a) / (b - a)
        # Fix the pass timing and bank angles at the apex, accelerate through the level crossing.
        v = u - [0.30, 0.37, 0.49, 0.38, 0.18][i] * np.sin(2 * np.pi * u) / (2 * np.pi)
        s[6] = b8.sample(a + (b - a) * v)[6]
    return s


def pose(t):
    return sample(t)[:6]


def cam(t):
    x, y, z, h, a, l, bank = sample(t)
    v = angles(h, a)
    c, s = cos(np.radians(bank)), sin(np.radians(bank))
    v[:2] = np.array([[c, -s], [s, c]]) @ v[:2]
    return np.array([x, y, z]), v, l / 36.0
