"""R11 lengthwise pursuit. Every ship and every thruster stays on one parallel track."""

from voyage_cruise import compact, names, spline, smooth, ease, np, sin, cos, pi, tau, json, Path

# Seconds, camera position in the coasting frame, heading/elevation, lens.
keys = np.array(
    [
        [0, 392.4, 185.6, 105.9, -18, -27, 45],
        [2.2, 394.6, 179, 109, -19.3, -24.5, 42],
        [5.7, 411, 137, 124, -21, -19, 38],
        [9.2, 460, 42, 162, -25.5, -15, 35],
        [13, 555, -146, 222, -31.8, -13.4, 33],
        [17.5, 689, -416, 334, -37, -15, 31.6],
        [21, 788, -735, 451, -37, -17.2, 30],
        [25, 878, -1100, 594, -34, -18.3, 29.2],
        [32, 945, -1480, 633, -29, -17.9, 29],
        [39, 998, -1770, 610, -26.7, -16, 29],
        [47, 1040, -2070, 546, -24.7, -13.8, 29],
        [56, 1145, -2360, 483, -24.5, -11.7, 28.6],
        [63, 1267, -2690, 434, -26.7, -9.5, 27.9],
        [71, 1330, -3090, 463, -30.6, -8.9, 26.6],
        [79, 1260, -3330, 519, -31.2, -8.6, 25.9],
        [83, 1230, -3420, 540, -29.7, -8.4, 25.9],
        [90, 1640, -3880, 700, -26, -9.3, 27.5],
        [96, 2340, -4920, 851, -24.5, -9.1, 28.6],
        [103, 3470, -7290, 1110, -21.7, -8.25, 29.2],
        [109, 4350, -10100, 1470, -20.2, -7.5, 29.5],
        [115, 5260, -13200, 1890, -17.2, -5.95, 30.3],
        [121, 6150, -17800, 2160, -14.6, -5.7, 29.9],
        [128, 5930, -23200, 1990, -10.15, -4.27, 29.9],
        [133, 5310, -25500, 1770, -7.7, -3.5, 30.7],
        [140, 3950, -26600, 1540, -5.45, -2.45, 32],
        [149, 2040, -27200, 1100, 0, 0, 32],
        [154, 2040, -27300, 1100, 0, 0, 32],
        [161, 2040, -27400, 1100, 0, -0.65, 32],
        [165, 2040, -27500, 1100, 0, -3.9, 30.6],
        [169.8, 2040, -27600, 1100, 0, -10.05, 29.5],
        [173, 2040, -27700, 1100, 0, -11.1, 29],
        [182, 2040, -27800, 1100, 0, -12.25, 28],
    ],
    float,
)


def pose(t):
    return spline(keys, t)


def cam(t):
    x, y, z, h, a, l = pose(t)
    h, a = np.radians([h, a])
    f = np.array([sin(h) * cos(a), cos(h) * cos(a), sin(a)])
    r = np.array([cos(h), -sin(h), 0])
    return np.array([x, y, z]), np.stack([r, np.cross(r, f), f]), l / 36


def world(t):
    return np.array([0.0, t * 920.0, 0.0])


slots = compact - [0, 0, 125]
slots[[11, 28], 0] *= 1.08
slots[[24, 26], 1] -= 170
# Avoid projected overlap by giving each pair an independent flight corridor.
slots[[3, 10], 0] = [-632, 632]
slots[[11, 28], 0] = [-492, 492]
slots[[23, 25], 2] = -209
slots[[24, 26], 0] = [-272, 272]
slots[[5, 6], 0] = [-141, 141]
slots[[5, 6], 2] = 454
slots[27, 2] = 560
slots[[19, 20], 0] = [-1005, 1005]
slots[[7, 16], 2] = -468
slots[[14, 15, 17, 18], 2] = -584
slots[[8, 9], 2] = [-584, -695]
slots[[21, 22], 2] = -695
# Center of the camera is the gap between the four leading flights.
g = np.arange(256)
col = g % 16 - 7.5
row = g // 16 - 7.5
ring = np.maximum(abs(col), abs(row)) - 0.5
block = np.maximum(abs(np.floor((g % 16) / 4) - 1.5), abs(np.floor((g // 16) / 4) - 1.5))
hero = 119


def axis(k, step, breaks):
    return np.sign(k) * (step * abs(k) + np.floor(abs(k) / 4) * breaks)


X = (
    2040
    + axis(col, 4080, 1880)
    + np.sign(col) * (np.where(abs(col) >= 2, 1820, 0) + np.where(abs(col) >= 6, 1470, 0))
)
Z = (
    1100
    + axis(row, 2200, 960)
    + np.sign(row) * (np.where(abs(row) >= 2, 880, 0) + np.where(abs(row) >= 6, 850, 0))
    - 370 * (abs(col) - 0.5)
)
centers = np.stack([X, np.zeros_like(X), Z], axis=1)
tracks = centers[:, None, :] + slots[None, :, :]
# Approach begins in the same lanes later used for cruise. Synchronized pairs settle
# by matching speed asymptotically, without an abrupt halt in the camera frame.
settle = np.array(
    [
        0,
        55,
        58,
        33,
        49,
        28,
        27,
        50,
        66,
        69,
        34,
        62,
        57,
        49,
        53,
        55,
        50,
        68,
        67,
        64,
        64,
        57,
        59,
        45,
        61,
        46,
        61,
        24,
        62,
        59.0,
    ]
)


def lead(t):
    v = 136.0
    delay = np.logaddexp(0, (settle - t) / 1.75) * 1.75 * v
    delay[0] = 0
    return slots[:, 1] - delay


# Different files approach at different distances so silhouettes grow into ordered rows.
meeting = np.select(
    [ring == 0, ring == 1, ring == 2, ring == 3],
    [106.0, 123.0, 133.0, 138.0],
    default=145.0 + (ring - 4) * 1.3,
)
meeting += np.where(row > 0, -1.6, 1.6) + np.where(col > 0, 1.0, -1.0)
meeting[120] = 95
meeting[135] = 92
meeting[136] = 104
meeting[ring == 1] += 1.65 * col[ring == 1] - 3.2
# A stepped wedge. Keep the center ahead, progressively recess the outer flying wings.
lateral = abs(col) - 0.5
vertical = abs(row) - 0.5
lag = (3650 + 1550 * np.sign(col)) * lateral + 2450 * vertical + 4370 * (col > 0) + 2020 * (row > 0)
meeting = 106 + 4.5 * lateral + 2.1 * vertical
meeting[ring == 1] += 6.0 - 1.6 * col[ring == 1]
meeting[ring >= 2] = 142.0 + 1.65 * (ring[ring >= 2] - 2) + 0.14 * row[ring >= 2]
meeting[103] += 8.2
meeting[118] += 4.9
meeting[135] = 91
meeting[120] = 89
meeting[136] = 97
lag += np.where(col < 0, 2650 * np.maximum(0, lateral - 1), 0)
lag -= np.where(col > 1.0, 1670, 0)
lag -= np.where((col > 1.0) & (vertical > 0), 1160, 0)
initial = tracks[:, :, 1].copy()
initial[hero] = lead(0)
# Each unit accelerates as a single flight. Stagger the initial flashes by ship type.
ripple = np.array(
    [
        0.55,
        0.29,
        0.25,
        0.13,
        0.12,
        0,
        0,
        0.2,
        0.48,
        0.41,
        0.13,
        0.27,
        0.29,
        0.12,
        0.22,
        0.3,
        0.2,
        0.48,
        0.49,
        0.32,
        0.32,
        0.3,
        0.3,
        0.45,
        0.33,
        0.45,
        0.33,
        0.02,
        0.27,
        0.25,
    ]
)
ripple[0] = 0.01
ripple[[11, 28, 24, 26]] = ripple[0]
launch0 = (
    np.array([133.0, 137.4, 140.4, 142.9, 144.8, 146.4, 147.9, 149.2])[ring.astype(int)]
    + 0.38 * col
    + 0.23 * row
    + 0.24 * (np.abs(col) - np.abs(row))
)
launch0[hero] = 132.8
launch0[[120, 135, 136]] = [133.7, 134.4, 135.2]
launch = launch0[:, None] + ripple[None, :]
subsidiary = np.zeros_like(launch)


def coasting(t):
    ar = np.logaddexp(0, (meeting - t) / 3.2) * 3.2
    rel = slots[None, :, 1] - lag[:, None] - ar[:, None] * 530
    rel[hero] = lead(t)
    return rel


def travel(dt):
    return dt**2 / (dt + 2.2)


# Use a common cruise speed after rendezvous. Allow a little extra distance in the
# center to reveal the depth of the departing formation at oblique angles.
finish = 165.0
goal = 121000 - 3950 * lateral - 2020 * vertical - 180 * ring**2
elapsed = finish - launch
speed = (goal[:, None] + lag[:, None]) / travel(elapsed)


def dynamics(t):
    xyz = tracks.copy()
    age = t - launch
    y = coasting(t)
    y += speed * travel(np.maximum(0, age))
    if t > finish:
        u = t - finish
        vf = speed * (1 - (2.2 / (elapsed + 2.2)) ** 2)
        y = coasting(t) + goal[:, None] + lag[:, None] + vf * u + (7550 - vf) * u * u / (u + 1.9)
    xyz[:, :, 1] = y
    prime = launch - 6.25
    r = smooth(0, 1, (t - prime) / 5.95)
    b = (0.43 + 0.57 * np.exp(-(((age - 0.52) / 0.92) ** 2))) * smooth(-0.21, 0.27, age)
    f = np.exp(-(((age - 0.15) / 0.32) ** 2))
    return xyz, age, r, b, f
