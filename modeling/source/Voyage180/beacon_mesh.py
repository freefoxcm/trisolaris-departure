"""Build the B36/B39 position and paint buffer from the freshly built metric hull."""
import json
from pathlib import Path

import bpy
import numpy as np

base = Path(__file__).resolve().parent
dest = base / "beacon"
dest.mkdir(exist_ok=True)
scene = bpy.context.scene
scene.frame_set(1)
ship = scene.objects["Mothership"]
palette, _ = json.loads((base / "voyage39/recipe.json").read_text(encoding="utf8"))
skip = ("尾流","焰","尾迹","雾","辉光体","光晕","尾羽","尾喷光","光束","羽流")


def field(items, prop, dtype):
    a = np.empty((len(items), 3), dtype=dtype)
    items.foreach_get(prop, a.ravel())
    return a


with (dest / "Mothership_0.bin").open("wb") as stream:
    for obj in [ship, *ship.children_recursive]:
        if obj.type != "MESH" or obj.hide_render or any(x in obj.name for x in skip):
            continue
        mesh = obj.data
        if not mesh.polygons:
            continue
        w = np.array(obj.matrix_world.to_3x3())
        p = field(mesh.vertices, "co", "f") @ w.T
        p += np.array(obj.matrix_world.translation - ship.matrix_world.translation)
        faces = field(mesh.loop_triangles, "vertices", "i")
        mat = np.empty(len(faces), "i")
        mesh.loop_triangles.foreach_get("material_index", mat)
        colors = np.array([palette.get(m.name, m.diffuse_color[:3]) if m else (0, 0, 0)
                           for m in mesh.materials] or [(0, 0, 0)])
        data = np.zeros((len(faces), 3, 10), "<f")
        data[:, :, :3] = p[faces]
        data[:, :, 6:9] = colors[mat, None]
        data.tofile(stream)
