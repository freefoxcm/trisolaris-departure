from slipstream.flight import *
import slipstream.flight as b10


# Keep the old fly-by until the view has turned past the starboard rail.
# The extra displacement grows smoothly in the flagship frame.
def sample(t):
    p = b10.sample(t)
    if t <= 185.5:
        return p
    u = smooth(185.5, 191.6, t)
    v = smooth(190.0, 201.0, t)
    p[:6] += (
        np.array(
            [
                244.0 + 105.0 * v,
                493.0 + 286.0 * v,
                60.0 + 41.0 * v,
                -0.1 - 1.25 * v,
                1.14 - 0.86 * v,
                -0.85 - 0.18 * v,
            ]
        )
        * u
    )
    # Hold headroom for the antenna during the last part of the turn.
    p[4] += 1.64 * smooth(185.5, 188.9, t) * (1.0 - smooth(188.9, 195.8, t))
    return p


def pose(t):
    return sample(t)[:6]


def cam(t):
    x, y, z, h, a, l, bank = sample(t)
    v = angles(h, a)
    c, s = cos(np.radians(bank)), sin(np.radians(bank))
    v[:2] = np.array([[c, -s], [s, c]]) @ v[:2]
    return np.array([x, y, z]), v, l / 36.0
