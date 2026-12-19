import bpy as b, numpy as np, sys, math
from mathutils import Vector as V, Matrix
from pathlib import Path
from collections import defaultdict

s = b.context.scene
d = Path(__file__).resolve().parent
w = d.parents[1] / "work" / "B52"
r = s.objects["Mothership"]
fleet = "Keel" in b.data.filepath
fleetmap = {str(o["舰号"]).zfill(2): o for o in r.parent.children if o.type == "MESH"}


def find(k, pat):
    li = [q for q in fleetmap[k].children_recursive if pat in q.name]
    assert len(li) == 1, (k, pat, [q.name for q in li])
    return li[0]


def parts(o):
    m = o.data
    g = defaultdict(list)
    for edge in m.edges:
        a, b = edge.vertices
        g[a].append(b)
        g[b].append(a)
    seen = set()
    for j in range(len(m.vertices)):
        if j in seen:
            continue
        stack = [j]
        ids = []
        while stack:
            a = stack.pop()
            if a in seen:
                continue
            seen.add(a)
            ids.append(a)
            stack.extend(g[a])
        yield sorted(ids)


def rel(k, q):
    return Matrix.Translation(-fleetmap[k].matrix_world.translation) @ q.matrix_world
