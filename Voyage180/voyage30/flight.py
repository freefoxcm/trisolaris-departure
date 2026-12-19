"""B30. Preserve B29 through the zero crossing and at the flagship flyby."""

from flow29.flight import *
import flow29.flight as prior


def edge(s):
    def b(x):
        return prior.bank29(x / 0.9)

    h = 0.005
    return (s, b(s), (b(s + h) - b(s - h)) / (2 * h), (b(s + h) + b(s - h) - 2 * b(s)) / (h * h))


knots = [edge(154.12), (156.36, 52.0, 0.0, -13.0), (159.80, -42.0, 0.0, 16.0), edge(162.90)]


def segment(left, right):
    s, y, v, a = left
    z, b, w, j = right
    dt = z - s
    c = [y, v * dt, a * dt * dt * 0.5]
    return np.r_[
        c,
        np.linalg.solve(
            [[1, 1, 1], [3, 4, 5], [6, 12, 20]],
            [b - sum(c), w * dt - c[1] - 2 * c[2], j * dt * dt - 2 * c[2]],
        ),
    ]


arcs = [segment(x, y) for x, y in zip(knots, knots[1:])]


def bank30(t):
    s = 0.9 * t
    if not knots[0][0] < s < knots[-1][0]:
        return prior.bank29(t)
    for i, c in enumerate(arcs):
        if s <= knots[i + 1][0]:
            u = (s - knots[i][0]) / (knots[i + 1][0] - knots[i][0])
            a = np.polynomial.polynomial.polyval(u, c)
            if i == 1:
                a -= 94.0 * 17.0 * (u - 0.5) * (u * (1.0 - u)) ** 3
            return a


def cam(t):
    eye, view, lens = prior.cam(t)
    if knots[0][0] < 0.9 * t < knots[-1][0]:
        delta = np.radians(bank30(t) - prior.bank29(t))
        c, s = np.cos(delta), np.sin(delta)
        view = view.copy()
        view[:2] = np.array([[c, -s], [s, c]]) @ view[:2]
    return eye, view, lens


# Short longitudinal leads. Ships keep the same lanes and final stations.
leads = [
    (1, 20.2, 22.12, 22.42, 26.55, 186.0),
    (4, 21.75, 24.72, 24.89, 28.65, 204.0),
    (7, 24.8, 29.35, 29.64, 35.85, 420.0),
    (16, 24.5, 29.51, 29.73, 35.89, 485.0),
    (15, 27.4, 30.68, 31.0, 34.84, 228.0),
]


def dynamics(t):
    xyz, age, r, b, f = prior.dynamics(t)
    s = t * 0.9
    if 20 < s < 36:
        xyz = xyz.copy()
        for i, start_s, full, leave, end_s, advance in leads:
            xyz[hero, i, 1] += advance * smooth(start_s, full, s) * (1.0 - smooth(leave, end_s, s))
    return xyz, age, r, b, f
