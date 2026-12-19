from mechanics import *


def door():
    k = "27"
    hull = ships[k]
    # Original front sheet, bevels, glass and markings slide along the original x-axis.
    times = [
        (1, 1.0),
        (512, 1.0),
        (708, 0.0),
        (2085, 0.0),
        (2252, 1.0),
        (2354, 1.0),
        (2496, 0.0),
        (2580, 0.0),
    ]
    for pat, lo, hi in [("闭合压力门", 3160, 4144), ("玻璃夹层", 0, 4970)]:
        q = find(k, pat)
        assert q.data.users == 1
        q.shape_key_add(name="Basis")
        block = q.shape_key_add(name="B52 C08 滑门行程")
        for p in block.data[lo:hi]:
            p.co.x += 3.24
        program(block, "value", times)
    track = node(k, "C08 · 门扇随动托架", hull)
    program(track, "location", [(f, (3.24 * u, 0, 0)) for f, u in times])
    for ob in list(hull.children_recursive):
        if ob.type == "FONT":
            st = ob.data.body.strip()
            if "LOCKED" in st:
                ob.data = ob.data.copy()
                ob.data.body = "C08    /    27"
                ob.parent = track
            elif "EVA" in st or "PRESSURE" in st:
                ob.parent = track
    # Keep stairs and rail. Rebuild six dogs separately on the two jambs.
    q = find(k, "机械压锁")
    trim(q, [(0, 1024)])
    q.name = "27 · C08 下踏板与固定护栏"
    kit = Kit(k)
    kit.box((-13.37, 14.569, -34.916), (2.74, 0.121, 0.483), "b")
    kit.box((-13.37, 14.633, -35.118), (2.36, 0.026, 0.038), "s")
    for j in range(8):
        kit.box(
            (-15.64 + j * 0.099, 14.568, -34.85),
            (0.054, 0.062, 0.257),
            "u" if j % 2 else "n",
            0.022,
            Matrix.Rotation(0.34, 3, "Y"),
        )
    for sg in [-1, 1]:
        x = -13.5 + sg * 2.31
        for z in [-30.42, -32.41, -34.33]:
            kit.box((x, 14.556, z), (0.524, 0.13, 0.403), "h")
            kit.box((x, 14.63, z), (0.423, 0.064, 0.319), "s")
            kit.box((x, 14.661, z), (0.24, 0.024, 0.195), "g")
    finish(kit, "C08 · 铭牌和磨亮的锁座", track)
    # Fixed rails sit above and beneath the panel. Stops are clear of the glass at full travel.
    kit = Kit(k)
    for z in [-28.881, -35.77]:
        kit.box((-11.81, 14.42, z), (9.37, 0.34, 0.123), "t")
        kit.rod((-16.49, 14.538, z), (-7.27, 14.538, z), 0.062, "s", 18)
        for i in range(8):
            kit.box((-16.21 + i * 1.237, 14.26, z), (0.187, 0.592, 0.275), "g")
            kit.bolt((-16.21 + i * 1.237, 14.57, z), Y, 0.048)
    for z in [-28.89, -35.77]:
        kit.box((-6.824, 14.18, z), (0.552, 0.9, 0.392), "t")
        kit.box((-6.949, 14.625, z), (0.31, 0.13, 0.285), "u")
        kit.rod((-7.434, 14.3, z), (-6.985, 14.3, z), 0.095, "s")
    kit.box((-16.746, 14.14, -32.368), (0.57, 0.7, 5.717), "t")
    finish(kit, "C08 · 导轨与缓冲端挡", hull)
    # Leading side travels with the leaf. Fixed left dogs are outside the swept edge until seated.
    for sg in (-1, 1):
        par = hull if sg == -1 else track
        kit = Kit(k)
        if sg == 1:
            kit.box((-10.559, 14.104, -32.35), (0.584, 0.65, 5.995), "t")
            for z in [-29.23, -35.436]:
                kit.box((-10.559, 14.14, z), (0.58, 0.63, 0.52), "u")
                kit.rod(
                    (-10.559, 14.14, z), (-10.559, 14.14, -28.878 if z > -30 else -35.774), 0.11, "a"
                )
        for i, z in enumerate((-30.42, -32.41, -34.33)):
            x = -13.5 + 3.064 * sg
            kit.box((x, 14.508, z), (0.52, 0.488, 0.653), "g", 0.062)
            kit.box((x, 14.786, z), (0.54, 0.245, 0.448), "t")
            kit.rod((x, 14.82, z), (x, 14.996, z), 0.139, "c", 8)
            kit.bolt((x, 15.01, z), Y, 0.09)
            lock = node(k, "C08 压锁 " + str(sg) + " " + str(i), par, (x, 14.963, z))
            delay = [11, 0, 19][i] + (4 if sg == 1 else 0)

            def keys(free, fixed):
                return [
                    (f + delay, vv)
                    for f, vv in [
                        (1, free),
                        (713, free),
                        (738, fixed),
                        (2032, fixed),
                        (2056, free),
                        (2500, free),
                        (2526, fixed),
                    ]
                ]

            program(lock, "rotation_euler", [(f, (0, radians(a), 0)) for f, a in keys(81 * sg, 0)])
            ident = "p" + str(sg) + str(i)
            led(ident, "C08 锁定 " + ident, (0.21, 1, 0.601), keys(0.0, 3.39))
            program(
                palette[ident].node_tree.nodes["Principled BSDF"].inputs["Base Color"],
                "default_value",
                keys((0.016, 0.023, 0.023, 1), (0.21, 0.68, 0.49, 1)),
            )
            a = Kit(k)
            a.box((-0.373 * sg, 0.044, 0), (0.944, 0.171, 0.305), "a")
            a.box((-0.694 * sg, -0.107, 0), (0.228, 0.376, 0.249), "g")
            a.rod((-0.694 * sg, -0.261, 0), (-0.694 * sg, -0.296, 0), 0.091, "s")
            a.box((-0.499 * sg, 0.139, 0), (0.302, 0.058, 0.154), "n")
            a.box((-0.499 * sg, 0.172, 0), (0.239, 0.032, 0.083), ident)
            a.rod((0, 0.097, 0), (0, 0.198, 0), 0.12, "u", 8)
            finish(a, "C08 · 偏心压爪 " + ident, lock)
        finish(kit, "C08 · 驱动梁 " + str(sg), par)
    seq = [
        (1, 1.1),
        (496, 1.1),
        (523, 5),
        (684, 3.3),
        (755, 0),
        (2011, 0),
        (2035, 5),
        (2111, 1.6),
        (2330, 1.2),
        (2354, 5.7),
        (2375, 1.2),
        (2395, 5.7),
        (2423, 1.4),
        (2454, 5.4),
        (2497, 2.1),
        (2546, 0),
    ]
    led("c08", "气闸警戒灯", (1, 0.274, 0.028), seq)
    program(
        palette["c08"].node_tree.nodes["Principled BSDF"].inputs["Base Color"],
        "default_value",
        [(f, (0.036 + 0.12 * v, 0.021 + 0.039 * v, 0.009, 1)) for f, v in seq],
    )
    kit = Kit(k)
    kit.box((-13.59, 14.696, -28.45), (4.52, 0.626, 0.318), "g")
    for j in range(4):
        kit.box((-15.14 + j * 1.03, 15.01, -28.45), (0.907, 0.105, 0.181), "c08")
    finish(kit, "门楣 · 关舱警戒灯", hull)
    practical(
        k,
        "门楣 · 警示反照",
        hull,
        (-13.64, 15.41, -28.73),
        (1, 0.372, 0.112),
        [(f, v * 19) for f, v in seq],
        0.56,
    )
    for ob in hull.children_recursive:
        if ob.type == "LIGHT" and "廊下照明" in ob.name:
            program(ob.data, "energy", [(f, 76 + 220 * u) for f, u in times])
    hull["B52"] = "C08 / 滑门、压锁和灯控"
