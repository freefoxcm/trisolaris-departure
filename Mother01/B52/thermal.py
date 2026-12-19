from mechanics import *


def cooling(k):
    q = find(k, "高开度散热" if k == "14" else "待机百叶")
    W, H, N = (34.9, 19.84, 9) if k == "14" else (25.1, 14.12, 12)
    step = 0.723 * H / N
    span = W * 0.413
    # Use the panel's true local axes and both banks of original shaft centres.
    p = [v.co.copy() for v in q.data.vertices]
    U = (p[129] - p[128]).normalized()
    Vv = (p[131] - p[130]).normalized()
    normal = U.cross(Vv)
    A = basis(U, Vv, normal)
    assert A.determinant() > 0.999
    drops = []
    for bank in range(2):
        st = 128 + bank * (N + 3) * 32
        center = sum(p[st : st + 32], V((0, 0, 0))) / 32
        assert (p[st + 1] - p[st]).length > 0.8 * span
        drops.append((st + 32, st + 32 * (N + 1)))
        H0 = 0.11 + step * 0.504 + 0.044
        hub = node(k, "散热轴列 " + str(bank), q, center, A)
        kit = Kit(k)
        for sg in [-1, 1]:
            kit.box(
                (sg * span * 0.483, 0, H0 * 0.49),
                (0.029 * span, N * step + 0.07, H0 + 0.15),
                "t",
                0.058,
            )
            kit.box(
                (sg * span * 0.483, 0, H0 + 0.086), (0.02 * span, N * step - 0.13, 0.063), "s", 0.036
            )
            for j in range(N):
                y = (j - (N - 1) * 0.5) * step
                kit.bolt((sg * 0.483 * span, y, H0 + 0.127), Z, 0.067)
        for j in range(N - 1):
            kit.rod(
                (-0.443 * span, (j + 0.5 - N * 0.5 + 0.5) * step, 0.174),
                (0.443 * span, (j + 1 - N * 0.5) * step, 0.174),
                0.066,
                "h" if j % 4 else "c",
            )
        kit.box((span * 0.407, -step * N * 0.511, H0 * 0.5), (span * 0.114, 0.46, H0), "g")
        seq = [
            (1, 0.24),
            (540, 2.94),
            (900, 2.91),
            (1280, 0.44),
            (2161, 0.37),
            (2190 + bank * 25, 3.51),
            (2278 + bank * 24, 2.18),
            (2340, 0.39),
        ]
        name = k + "bank" + str(bank)
        led(name, "热控指示 " + k + str(bank), (1, 0.465, 0.081), seq)
        kit.box((span * 0.407, -step * N * 0.511, H0), (0.087 * span, 0.246, 0.084), name)
        finish(kit, "轴承座和散热芯 " + str(bank + 1), hub)
        for j in range(N):
            y = (j - (N - 1) * 0.5) * step
            pivot = node(k, "叶轴 %d-%02d" % (bank, j), hub, (0, y, H0))
            plate = Kit(k)
            plate.rod((-0.49 * span, 0, 0), (0.49 * span, 0, 0), 0.104, "g", 16)
            plate.box((0, 0, 0), (0.929 * span, 0.86 * step, 0.127), "a" if k == "14" else "g", 0.079)
            plate.box((0, -0.388 * step, 0.067), (0.917 * span, 0.071 * step, 0.052), "s")
            for sg in [-1, 1]:
                plate.rod(
                    (sg * 0.432 * span, 0, 0),
                    (sg * 0.463 * span, 0, 0),
                    0.148,
                    "c" if j % 4 == bank else "t",
                    12,
                )
                plate.box(
                    (sg * 0.391 * span, 0.14 * step, 0.068),
                    (0.042 * span, 0.347 * step, 0.031),
                    "u" if j == bank + 3 else "t",
                )
            finish(plate, "热控活动叶 %d-%02d" % (bank, j), pivot)
            delay = bank * (22 if k == "14" else 38) + j * 1.7
            seq = (
                [
                    (1, 13),
                    (475, 13),
                    (720, 71),
                    (1120, 53),
                    (1540, 24),
                    (2095, 10),
                    (2165, 10),
                    (2285, 72),
                    (2580, 66),
                ]
                if k == "14"
                else [
                    (1, 23),
                    (508, 12),
                    (570, 12),
                    (830, 49),
                    (980, 51),
                    (1300, 19),
                    (1890, 27),
                    (2320, 35),
                    (2580, 18),
                ]
            )
            program(pivot, "rotation_euler", [(f + delay, (radians(a), 0, 0)) for f, a in seq])
    trim(q, drops)
    q["B52 叶片数"] = N * 2
    ships[k]["B52"] = "双列热控 · 错时调节"
