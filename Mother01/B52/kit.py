from survey import *
import bmesh, random
from math import cos, sin, pi, tau
from mathutils.bvhtree import BVHTree

X = V((1, 0, 0))
Y = V((0, 1, 0))
Z = V((0, 0, 1))


def basis(u, v, z):
    return Matrix((u, v, z)).transposed()


I = Matrix.Identity(3)
palette = {}


def alloy(k, name, col, metal=0.65, rough=0.36, emit=0, scale=4):
    m = b.data.materials.new("B52 / " + name)
    palette[k] = m
    m.use_nodes = True
    m.diffuse_color = (*col, 1)
    t = m.node_tree
    N = t.nodes.new
    L = t.links.new
    p = t.nodes["Principled BSDF"].inputs
    p["Base Color"].default_value = (*col, 1)
    p["Metallic"].default_value = metal
    p["Roughness"].default_value = rough
    if emit:
        p["Emission Color"].default_value = (*col, 1)
        p["Emission Strength"].default_value = emit
        return m
    uv = N("ShaderNodeTexCoord")
    uv.location = (-1160, 160)
    n = N("ShaderNodeTexNoise")
    n.location = (-950, 160)
    L(uv.outputs["Object"], n.inputs[0])
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = 6
    n.inputs["Roughness"].default_value = 0.62
    ramp = N("ShaderNodeValToRGB")
    ramp.location = (-660, 230)
    for e, f, a in zip(ramp.color_ramp.elements, [0.55, 1.25], [0.26, 0.73]):
        e.position = a
        e.color = (*(v * f for v in col), 1)
    L(n.outputs[0], ramp.inputs[0])
    cur = N("ShaderNodeNewGeometry")
    cur.location = (-960, 510)
    rng = N("ShaderNodeMapRange")
    rng.location = (-740, 510)
    L(cur.outputs["Pointiness"], rng.inputs[0])
    rng.inputs[1].default_value = 0.535
    rng.inputs[2].default_value = 0.72
    rng.inputs[4].default_value = 0.34
    mix = N("ShaderNodeMixRGB")
    mix.location = (-340, 330)
    mix.inputs[2].default_value = (0.39, 0.373, 0.328, 1)
    L(rng.outputs[0], mix.inputs[0])
    L(ramp.outputs[0], mix.inputs[1])
    L(mix.outputs[0], p["Base Color"])
    rr = N("ShaderNodeMapRange")
    rr.location = (-350, -15)
    rr.inputs[3].default_value = rough - 0.17
    rr.inputs[4].default_value = rough + 0.17
    L(n.outputs[0], rr.inputs[0])
    L(rr.outputs[0], p["Roughness"])
    fine = N("ShaderNodeTexNoise")
    fine.location = (-880, -260)
    L(uv.outputs["Object"], fine.inputs[0])
    fine.inputs["Scale"].default_value = scale * 11
    fine.inputs["Detail"].default_value = 4
    bump = N("ShaderNodeBump")
    bump.location = (-350, -330)
    bump.inputs["Strength"].default_value = 0.24
    bump.inputs["Distance"].default_value = 0.026 / scale
    L(fine.outputs[0], bump.inputs["Height"])
    L(bump.outputs[0], p["Normal"])
    return m


alloy("n", "黑色密封条", (0.016, 0.022, 0.028), 0.17, 0.58)
alloy("g", "磷化钢", (0.077, 0.097, 0.127))
alloy("a", "旧镍铝", (0.32, 0.365, 0.395), 0.78, 0.32)
alloy("t", "钝化钛", (0.153, 0.192, 0.208), 0.75, 0.38)
alloy("w", "隔热瓷板", (0.53, 0.512, 0.44), 0.23, 0.39, scale=1.4)
alloy("y", "起吊黄漆", (0.81, 0.35, 0.044), 0.28, 0.43)
alloy("o", "氧化红漆", (0.455, 0.065, 0.021), 0.27, 0.42)
alloy("b", "烧蓝合金", (0.032, 0.089, 0.133), 0.62, 0.36)
alloy("c", "磷青铜", (0.41, 0.211, 0.078), 0.82, 0.33)
alloy("l", "检修灯", (1, 0.43, 0.127), 0.08, 0.3, 3.4)
alloy("v", "锁定指示", (0.19, 0.88, 0.63), 0.12, 0.27, 2.4)


def drop(o):
    b.data.objects.remove(o, do_unlink=True)


def trim(o, spans):
    assert o.data.users == 1
    bm = bmesh.new()
    bm.from_mesh(o.data)
    remove = [v for v in bm.verts if any(a <= v.index < e for a, e in spans)]
    print("trim", o.name, len(remove))
    bmesh.ops.delete(bm, geom=remove, context="VERTS")
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


def shift(o, a, e, v):
    assert o.data.users == 1
    for p in o.data.vertices[a:e]:
        p.co += V(v)
    o.data.update()


def circle(n):
    return [(cos(i * tau / n), sin(i * tau / n)) for i in range(n)]


def axis(v):
    v = V(v).normalized()
    x = v.orthogonal().normalized()
    return basis(x, v.cross(x), v)


def parent(k, o):
    par = fleetmap[k]
    o.parent = par
    o.matrix_parent_inverse = Matrix.Identity(4)
    col = "B52 · " + k + " / 服役细节"
    c = b.data.collections.get(col)
    if not c:
        c = b.data.collections.new(col)
        s.collection.children.link(c)
    c.objects.link(o)


def label(k, name, pos, rot, size, mat="w"):
    f = b.data.curves.new(name, "FONT")
    f.body = name
    f.size = size
    f.extrude = 0.004
    f.align_x = "CENTER"
    f.align_y = "CENTER"
    f.resolution_u = 4
    o = b.data.objects.new("B52 · " + k + " / " + name, f)
    parent(k, o)
    o.location = V(pos)
    o.rotation_euler = rot.to_euler()
    f.materials.append(palette[mat])
    return o


class Kit:
    def __init__(self, k, origin=(0, 0, 0), M=I):
        self.k = k
        self.origin = V(origin)
        self.M = M
        self.verts = []
        self.faces = []
        self.material = []

    def loft(self, rings, m, closed=False):
        start = len(self.verts)
        n = len(rings[0])
        for row in rings:
            self.verts.extend(row)
        f = []
        for j in range(len(rings) if closed else len(rings) - 1):
            a = start + j * n
            c = start + ((j + 1) % len(rings)) * n
            for i in range(n):
                q = (i + 1) % n
                f.append((a + i, a + q, c + q, c + i))
        if not closed:
            f.extend(
                [
                    tuple(reversed(range(start, start + n))),
                    tuple(range(len(self.verts) - n, len(self.verts))),
                ]
            )
        self.faces.extend(f)
        self.material.extend([m] * len(f))

    def box(self, p, sz, m="g", ch=None, R=I):
        a, h, z = [v * 0.5 for v in sz]
        c = min(a * 0.6, h * 0.6, ch if ch else min(a, h) * 0.15)
        lip = min(z * 0.42, c * 0.58, 0.045 * max(sz))
        P = V(p)
        rows = []
        for ht, d in [(-z, lip), (-z + lip, 0), (z - lip, 0), (z, lip)]:
            u = a - d
            v = h - d
            r = c - 0.52 * d
            rows.append(
                [
                    P + R @ V((i, j, ht))
                    for i, j in [
                        (-u + r, -v),
                        (u - r, -v),
                        (u, -v + r),
                        (u, v - r),
                        (u - r, v),
                        (-u + r, v),
                        (-u, v - r),
                        (-u, -v + r),
                    ]
                ]
            )
        self.loft(rows, m)

    def rod(self, a, b, r, m="a", n=20):
        a = V(a)
        b = V(b)
        v = b - a
        M = axis(v)
        h = min(v.length * 0.2, r * 0.14)
        self.loft(
            [
                [a + M @ V((x * f, y * f, z)) for x, y in circle(n)]
                for z, f in [(0, r - h), (h, r), (v.length - h, r), (v.length, r - h)]
            ],
            m,
        )

    def ring(self, p, ax, r, t, m="a", n=36, l=10):
        M = axis(ax)
        P = V(p)
        self.loft(
            [
                [P + M @ V(((r + t * u) * x, (r + t * u) * y, t * v)) for u, v in circle(l)]
                for x, y in circle(n)
            ],
            m,
            True,
        )

    def tube(self, points, r, m="n", n=14):
        pts = list(map(V, points))
        rings = []
        for i, p in enumerate(pts):
            v = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            if not i:
                x = v.orthogonal().normalized()
            y = v.cross(x).normalized()
            x = y.cross(v).normalized()
            rings.append([p + x * (a * r) + y * (b * r) for a, b in circle(n)])
        self.loft(rings, m)

    def bolt(self, p, ax=Z, r=0.06):
        p = V(p)
        u = V(ax).normalized() * r
        self.rod(p - 0.2 * u, p + 0.18 * u, r * 1.5, "n", 16)
        self.rod(p + 0.13 * u, p + 0.82 * u, r, "a", 6)
        self.rod(p + 0.8 * u, p + 0.86 * u, r * 0.46, "g", 6)

    def beam(self, a, b, w, h, m="t"):
        a = V(a)
        b = V(b)
        self.box((a + b) / 2, (w, h, (b - a).length), m, None, axis(b - a))

    def emit(self, title):
        name = "B52 · " + self.k + " / " + title
        v = [self.M @ V(p) + self.origin for p in self.verts]
        cen = V(np.mean(v, axis=0))
        mesh = b.data.meshes.new(name)
        mesh.from_pydata([p - cen for p in v], [], self.faces)
        mats = sorted(set(self.material))
        for i in mats:
            mesh.materials.append(palette[i])
        mesh.polygons.foreach_set(
            "material_index", np.array([mats.index(a) for a in self.material], "i")
        )
        assert not mesh.validate(verbose=True), name
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        assert all(e.is_manifold for e in bm.edges), name
        for f in bm.faces:
            f.smooth = True
        for e in bm.edges:
            e.smooth = e.calc_face_angle(0) < 0.55
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        o = b.data.objects.new(name, mesh)
        parent(self.k, o)
        o.location = cen
        print(name, len(mesh.polygons), flush=True)
        return o


def reduce_glow(o, match, factor):
    if o.data.users > 1:
        o.data = o.data.copy()
    used = {p.material_index for p in o.data.polygons}
    for i, m in enumerate(o.data.materials):
        if not m or i not in used or not match(m.name) or not m.node_tree:
            continue
        nm = m.copy()
        nm.name = "B52 / " + str(o.get("舰号", o.parent.get("舰号", ""))) + " / " + m.name
        o.data.materials[i] = nm
        for nd in list(nm.node_tree.nodes):
            if nd.type not in ["BSDF_PRINCIPLED", "EMISSION"]:
                continue
            inp = nd.inputs["Emission Strength"] if nd.type == "BSDF_PRINCIPLED" else nd.inputs[1]
            if inp.is_linked:
                tr = nm.node_tree
                v = tr.nodes.new("ShaderNodeMath")
                v.operation = "MULTIPLY"
                v.inputs[1].default_value = factor
                tr.links.new(inp.links[0].from_socket, v.inputs[0])
                tr.links.new(v.outputs[0], inp)
            else:
                inp.default_value *= factor
        print("tint", o.name, nm.name)
