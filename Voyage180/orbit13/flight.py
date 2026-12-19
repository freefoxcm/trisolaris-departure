from horizon.flight import *
import horizon.flight as b12


def sample(t):
    p = b12.sample(t)
    # Use the bank exit to move up and forward relative to the formation.
    # Settle onto a shallower track as the focal length increases.
    # Rise on the bank exit. The escorts are at the same altitude, so a
    # little extra elevation gives their projected silhouettes clearance.
    if t <= 184.5:
        return p
    u = smooth(184.5, 188.25, t)
    v = smooth(189.0, 201.0, t)
    lift = smooth(184.5, 187.7, t)
    p[:6] += np.array([-28.0, 280.0 - 98.0 * v, 0.0, -2.52 + 0.78 * v, -1.96 + 1.02 * v, 0.82]) * u
    p[2] += (210.0 - 57.0 * smooth(187.7, 200.8, t)) * lift
    return p


def pose(t):
    return sample(t)[:6]


def cam(t):
    x, y, z, h, a, l, bank = sample(t)
    v = angles(h, a)
    c, s = cos(np.radians(bank)), sin(np.radians(bank))
    v[:2] = np.array([[c, -s], [s, c]]) @ v[:2]
    return np.array([x, y, z]), v, l / 36.0
