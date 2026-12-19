from mechanics import *


def arm():
    k = "01"
    L = 3.26
    H = 3.01
    deck = node(k, "检修臂底座", r, (408.38, 92.27, -94.52), basis(-Y, X, Z))
    q = Kit(k)
    q.box((0, 0, -4.99), (2.33, 2.01, 0.69), "g", 0.29)
    q.box((0, 0, -4.62), (2.15, 1.95, 0.24), "a", 0.26)
    for x in (-0.81, 0.81):
        for y in (-0.7, 0.7):
            q.bolt((x, y, -4.49), Z, 0.095)
    q.rod(-Z * 4.58, -Z * 0.26, 0.56, "g", 40)
    for z, h, m, rad in [
        (-4.5, 0.47, "t", 0.81),
        (-4.08, 0.16, "h", 0.74),
        (-3.83, 1.7, "a", 0.606),
        (-2.1, 0.37, "n", 0.66),
        (-1.82, 0.83, "u", 0.68),
        (-1, 0.12, "s", 0.714),
        (-0.88, 0.42, "g", 0.77),
    ]:
        q.rod(Z * z, Z * (z + h), rad, m, 40)
    for j in range(10):
        a = j * pi / 5
        u = X * cos(a) + Y * sin(a)
        q.rod(0.585 * u - 3.96 * Z, 0.585 * u - 2.04 * Z, 0.061, "g")
        q.bolt(0.678 * u - Z * 4.01, Z, 0.059)
    for sg in [-1, 1]:
        q.box((0, 0.43 * sg, -0.345), (0.83, 0.191, 0.97), "t")
        q.rod((0, 0.32 * sg, 0), (0, 0.528 * sg, 0), 0.428, "a", 32)
    # Exposed high pressure hoses lead from the deck gland to the fixed shoulder manifold.
    for j in range(2):
        y = 0.16 * j - 0.125
        wire(
            q,
            [
                (-0.74, y, -4.54),
                (-0.92, y, -4.27),
                (-0.94, y, -3.84),
                (-0.83, y, -2.08),
                (-0.97, y, -1.24),
                (-0.58, y, -0.64),
            ],
            0.069,
            "o" if j else "n",
        )
    q.box((-0.75, 0, -2.85), (0.51, 0.57, 0.134), "t")
    # Socket tray with a missing socket and painted witness marks.
    q.box((0, 0.78, -2.09), (1.18, 0.535, 1.36), "g", 0.1)
    q.box((0, 1.01, -2.08), (1.02, 0.114, 1.17), "t", 0.08)
    for i in range(4):
        x = (i - 1.5) * 0.215
        q.rod((x, 1.043, -1.8), (x, 1.095, -1.8), 0.091, "n", 16)
        if i != 2:
            q.rod((x, 1.07, -1.8), (x, 1.18, -1.8), 0.079, "s", 6)
    q.box((0.104, 1.075, -2.074), (0.26, 0.033, 0.063), "u")
    q.box((0, 1.084, -2.413), (0.87, 0.06, 0.229), "n")
    q.rod((-0.45, 0.61, -1.18), (-0.45, 1.12, -1.18), 0.106, "a")
    q.ring((-0.45, 1.1, -1.18), X, 0.118, 0.034, "c")
    finish(q, "液压座 · 回油管与空套筒位", deck)
    stamp(k, deck, "M 07", (0, 1.12, -2.425), 0.175, "w", basis(-X, Z, Y))
    swing = node(k, "系留工具 · 旋转接头", deck, (-0.45, 1.1, -1.18))
    q = Kit(k)
    q.ring((0, 0.122, -0.038), Z, 0.089, 0.023, "a")
    wire(
        q,
        [
            (0, 0.189, -0.063),
            (0.052, 0.253, -0.21),
            (0.075, 0.318, -0.49),
            (0.047, 0.311, -0.68),
            (-0.008, 0.342, -0.86),
            (-0.003, 0.32, -1.03),
        ],
        0.026,
        "o",
    )
    q.ring((0, 0.323, -1.09), Y, 0.097, 0.026, "a")
    q.rod((0, 0.32, -1.178), (0, 0.32, -1.87), 0.064, "s")
    q.rod((0, 0.32, -1.225), (0, 0.32, -1.65), 0.09, "u", 18)
    for i in range(6):
        q.ring((0, 0.32, -1.28 - i * 0.06), Z, 0.088, 0.011, "n", 24)
    q.ring((0, 0.32, -1.98), Y, 0.144, 0.049, "s")
    q.rod((0, 0.26, -1.98), (0, 0.52, -1.98), 0.107, "t", 8)
    q.rod((0, 0.501, -1.98), (0, 0.53, -1.98), 0.078, "n", 6)
    finish(q, "套筒棘轮 · 编织保险绳", swing)
    shoulder = node(k, "肩轴", deck)
    elbow = node(k, "肘轴", shoulder, (L, 0, 0))
    head = node(k, "随动腕", elbow, (H, 0, 0))
    for i, (ob, size) in enumerate([(shoulder, L), (elbow, H)]):
        q = Kit(k)
        # Offset clevises keep the two links on opposite sides of the elbow.
        mid = -0.217 if not i else 0.217
        C = V((size / 2, mid, 0))
        q.box(C, (size - 0.12, 0.36, 0.465), "u" if not i else "d", 0.133)
        q.box(C + Z * 0.24, (size - 0.99, 0.321, 0.122), "g", 0.058)
        q.box(C + Y * 0.188, (size - 0.827, 0.048, 0.331), "g", 0.055)
        q.box(C + Y * 0.221, (size - 1.06, 0.033, 0.235), "u" if i else "d", 0.041)
        for j in (0, 1):
            p = X * size * j + Y * mid
            q.rod(p - Y * 0.21, p + Y * 0.21, 0.357, "t", 36)
            q.rod(p - Y * 0.39, p + Y * 0.559, 0.292, "a", 36)
            q.rod(p + Y * 0.55, p + Y * 0.604, 0.245, "g", 36)
            q.ring(p + Y * 0.601, Y, 0.17, 0.024, "s")
            q.rod(p + Y * 0.596, p + Y * 0.637, 0.109, "c", 8)
            for l in range(6):
                a = pi * l / 3
                q.bolt(p + Y * 0.603 + V((cos(a) * 0.207, 0, sin(a) * 0.207)), Y, 0.021)
        for x in [0.54, size - 0.54]:
            q.box((x, mid, 0.059), (0.136, 0.495, 0.621), "t", 0.038)
            q.bolt((x, mid + 0.25, 0.16), Y, 0.039)
        for j in range(2):
            y = mid - 0.09 + 0.177 * j
            wire(
                q,
                [
                    (0.24, y, 0.21),
                    (0.392, y, 0.351),
                    (0.646, y, 0.397),
                    (size - 0.686, y, 0.397),
                    (size - 0.378, y, 0.35),
                    (size - 0.215, y, 0.183),
                ],
                0.051,
                "o" if j + i == 2 else "n",
            )
        for x in [0.76, size - 0.757]:
            q.box((x, mid, 0.39), (0.097, 0.375, 0.124), "a")
        inset(q, 0.58, size - 0.58, 19, mid + 0.24, 0.082)
        for x in [0.698, 0.836, 0.974]:
            q.box((x, mid + 0.242, 0), (0.079, 0.019, 0.231), "n", 0.016, Matrix.Rotation(0.25, 3, "Y"))
        finish(q, ["主臂 · 双管夹和转轴", "前臂 · 探头支架"][i], ob)
        stamp(
            k, ob, ["A  /  07", "R  3"][i], (size * 0.585, mid + 0.243, 0), 0.165, "n", basis(-X, Z, Y)
        )
    led("scan", "探头工作环", (0.325, 0.774, 1.0), times([(1, 3.7), (129, 3.7), (146, 0.17), (159, 0)]))
    led("park", "归位销灯", (0.18, 1, 0.5), times([(1, 0), (168, 0), (174, 4.6), (181, 2.4)]))
    q = Kit(k)
    q.box((0, 0, -0.31), (0.493, 0.71, 0.73), "t")
    q.rod(-Z * 0.34, -Z * 0.705, 0.402, "g", 32)
    q.rod(-Z * 0.641, -Z * 0.849, 0.37, "d", 32)
    q.rod(-Z * 0.827, -Z * 0.926, 0.314, "i", 32)
    q.ring(-Z * 0.89, Z, 0.305, 0.049, "scan", 40)
    q.ring(-Z * 0.795, Z, 0.372, 0.03, "c", 32)
    q.box((0, 0.388, -0.576), (0.39, 0.116, 0.217), "n")
    q.box((0, 0.454, -0.575), (0.266, 0.027, 0.108), "park")
    finish(q, "光学检测头 · 冷光环", head)
    practical(
        k,
        "检视光斑",
        head,
        (0, 0, -1.014),
        (0.352, 0.731, 1.0),
        times([(1, 122), (109, 144), (127, 122), (143, 1), (149, 0)]),
        0.23,
    )
    practical(
        k,
        "归位确认",
        head,
        (0, 0.535, -0.58),
        (0.19, 1, 0.55),
        times([(1, 0), (168, 0), (174, 7), (181, 3.2)]),
    )
    # Time in 24 fps deck frames. Absolute wrist inclination stays vertical through the lift.
    for t in range(0, 194):
        f = 1 + (t - 1) * rd.fps / 24
        reach = 5.88 - 4.02 * between(t, 116, 163) - 0.19 * between(t, 162, 172)
        lift = -0.31 + 1.42 * between(t, 106, 135) - 1.66 * between(t, 154, 174)
        flex = -math.acos((reach**2 + lift**2 - L**2 - H**2) / (2 * L * H))
        a = math.degrees(math.atan2(lift, reach) - math.atan2(H * sin(flex), L + H * cos(flex)))
        g = a + math.degrees(flex)
        for ob, deg in [(shoulder, -a), (elbow, a - g), (head, g)]:
            key(ob, "rotation_euler", f, (0, radians(deg), 0))
        u = max(0, t - 117) / 24
        theta = 0.083 * sin(t * 0.116) + 0.217 * math.exp(-u * 0.74) * sin(5.9 * u)
        key(swing, "rotation_euler", f, (0.052 * sin(t * 0.096), theta, -0.11 + 0.123 * cos(0.12 * t)))
    s["B52 检修"] = "抬头、屈肘、腕部调平、归位确认"
    r["B52"] = "07 工位 · 探头归位"
