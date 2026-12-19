from pathlib import Path
import sys, math, json, time, bpy as b
from mathutils import Vector as V, Quaternion, Matrix
from math import radians, sin, cos, pi

d = Path(__file__).resolve().parent
w = d.parents[1] / "work" / "B52"
s = b.context.scene
rd = s.render
cy = s.cycles
fleet = "Keel" in b.data.filepath
tag = "F" if fleet else "M"
v = Path(b.data.filepath).stem[-3:]
r = s.objects["Mothership"]
ships = {str(o["舰号"]).zfill(2): o for o in r.parent.children if o.type == "MESH"}
args = sys.argv[sys.argv.index("--") + 1 :]


def val(v):
    try:
        return tuple(round(i, 4) for i in v)
    except:
        return v


def look(a):
    return val(a.matrix_world.to_quaternion() @ V((0, 0, -1)))
