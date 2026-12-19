from kit import *
from math import radians
from scene51 import rd, ships, tag, v, args

alloy("s", "磨亮耐磨环", (0.59, 0.547, 0.424), 0.89, 0.241, scale=7)
alloy("d", "暖白绝热釉", (0.398, 0.401, 0.347), 0.31, 0.398, scale=3.4)
alloy("h", "氧化钢", (0.164, 0.077, 0.034), 0.76, 0.41, scale=5)
alloy("u", "磨旧设备黄", (0.655, 0.255, 0.036), 0.52, 0.397, scale=5.1)
alloy("i", "检查镜头", (0.012, 0.071, 0.089), 0.64, 0.13)


def ease(t):
    t = min(max(t, 0), 1)
    return t * t * t * (10 + t * (-15 + 6 * t))


def between(f, a, e):
    return ease((f - a) / (e - a))


def key(o, p, f, value):
    setattr(o, p, value)
    o.keyframe_insert(data_path=p, frame=f)


def program(o, p, seq):
    for f, x in seq:
        key(o, p, f, x)


def node(k, title, base, pos=(0, 0, 0), R=I):
    e = b.data.objects.new("B52 · " + k + " / " + title, None)
    parent(k, e)
    e.parent = base
    e.location = V(pos)
    e.rotation_euler = R.to_euler()
    e.empty_display_size = 0.25
    return e


def finish(q, title, base):
    ob = q.emit(title)
    ob.parent = base
    return ob


def led(code, title, col, seq):
    mat = alloy(code, title, col, 0.15, 0.29, 0.01)
    p = mat.node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"]
    program(p, "default_value", seq)


def practical(k, title, base, at, colour, seq, rad=0.15):
    l = b.data.lights.new("B52 · " + k + " / " + title, "POINT")
    o = b.data.objects.new(l.name, l)
    parent(k, o)
    o.parent = base
    o.location = V(at)
    l.color = colour
    l.shadow_soft_size = rad
    program(l, "energy", seq)
    return o


def inset(q, x0, x1, n, y, z, w=0.034):
    rng = random.Random(365 + n)
    for j in range(n):
        x = rng.uniform(x0, x1)
        width = rng.uniform(0.025, 0.16)
        q.box(
            (x, y, z + rng.uniform(-w, w)),
            (width, 0.009, rng.uniform(0.008, 0.029)),
            rng.choice(["h", "s", "a"]),
        )


def wire(q, pts, rad=0.045, m="n"):
    pts = list(map(V, pts))
    pp = []
    for j in range(len(pts) - 1):
        a, c, e, f = [pts[min(max(h, 0), len(pts) - 1)] for h in (j - 1, j, j + 1, j + 2)]
        for i in range(5):
            t = i * 0.2
            pp.append(
                (
                    2 * c
                    + (e - a) * t
                    + (2 * a - 5 * c + 4 * e - f) * t * t
                    + (-a + 3 * c - 3 * e + f) * t**3
                )
                * 0.5
            )
    q.tube(pp + [pts[-1]], rad, m, 14)


def times(seq):
    return [(1 + (f - 1) * rd.fps / 24.0, x) for f, x in seq]


def stamp(k, base, txt, pos, sz, mat="w", M=None):
    o = label(k, txt, pos, M or basis(X, Z, -Y), sz, mat)
    o.parent = base
    return o
