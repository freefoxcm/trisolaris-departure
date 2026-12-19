"""Export static B52 web meshes. Run in Blender with -- followed by optional hull IDs."""

import base64
import gzip
import json
import struct
import sys
from pathlib import Path

import bpy
import numpy as np

root = Path(__file__).resolve().parents[1]
output = root / "docs" / "models"
output.mkdir(exist_ok=True)
scene = bpy.context.scene
scene.frame_set(2110)
graph = bpy.context.evaluated_depsgraph_get()
objects = json.loads((root / "positions-R10.json").read_text(encoding="utf8"))
credits = {s["id"]: s for s in json.loads((root / "fleet.json").read_text(encoding="utf8"))}


def paint(mat):
    """Use authored viewport paint for procedural materials and sample constant nodes."""
    if not mat:
        return (110, 120, 130, 0)
    rgb = mat.diffuse_color[:3]
    glow = 0
    if mat.node_tree:
        for node in mat.node_tree.nodes:
            if node.type == "EMISSION":
                rgb = node.inputs[0].default_value[:3]
                glow = 1
                break
            if node.type == "BSDF_PRINCIPLED":
                if not node.inputs[0].is_linked or np.allclose(rgb, 0.8):
                    rgb = node.inputs[0].default_value[:3]
                if node.inputs[0].is_linked and np.allclose(rgb, 0.8):
                    # A number of hull paints store all their color in the first ramp.
                    ramp = next((n.color_ramp for n in mat.node_tree.nodes if n.type == "VALTORGB"), None)
                    rgb = ramp.evaluate(0.45)[:3] if ramp else (0.16, 0.18, 0.21)
                if node.inputs["Emission Strength"].default_value > 0.5:
                    emission = node.inputs["Emission Color"].default_value[:3]
                    if max(emission) > 0.001:
                        rgb = emission
                        glow = 1
    return (*np.rint(np.clip(rgb, 0, 1) ** (1 / 2.2) * 255).astype(int), glow)


def field(collection, attr, width, dtype):
    data = np.empty(len(collection) * width, dtype=dtype)
    collection.foreach_get(attr, data)
    return data.reshape(-1, width)


def parts(ship):
    inv = ship.matrix_world.to_quaternion().inverted().to_matrix()
    for obj in [ship, *ship.children_recursive]:
        if obj.hide_render or obj.type not in {"MESH", "CURVE", "FONT"}:
            continue
        if any(tag in obj.name for tag in ("体积尾焰", "尾流", "喷流", "体积光")):
            continue
        ev = obj.evaluated_get(graph)
        mesh = ev.to_mesh()
        try:
            if mesh is None or not mesh.loop_triangles:
                continue
            xyz = field(mesh.vertices, "co", 3, "f")
            matrix = ev.matrix_world
            xyz = xyz @ np.array(inv @ matrix.to_3x3(), "f").T
            xyz += np.array(inv @ (matrix.translation - ship.matrix_world.translation), "f")
            faces = field(mesh.loop_triangles, "vertices", 3, "i")
            ids = field(mesh.loop_triangles, "material_index", 1, "i").ravel()
            colors = np.array([paint(m.material) for m in ev.material_slots] or [paint(None)], "u1")
            yield xyz, faces, colors[ids]
        finally:
            ev.to_mesh_clear()


def simplify(xyz, faces, colors, grid):
    # Collapse subpixel details onto the mean of the original positions in each cell.
    cells = np.rint(xyz * grid).astype(np.int64)
    key = (cells[:, 0] << 36) + (cells[:, 1] << 18) + cells[:, 2]
    _, remap, counts = np.unique(key, return_inverse=True, return_counts=True)
    remap = remap.ravel()
    xyz = np.stack([np.bincount(remap, axis) / counts for axis in xyz.T], axis=1)
    a, b, c = remap[faces].T
    keep = (a != b) & (b != c) & (a != c)
    # Preserve triangle order for the delta compressor.
    indices = np.stack((a[keep], b[keep], c[keep]), axis=1)
    used, order, mapping = np.unique(indices, return_index=True, return_inverse=True)
    perm = order.argsort()
    return xyz[used[perm]], perm.argsort()[mapping.ravel()].reshape(-1, 3), colors[keep]


def export(number, ship):
    if number in credits:
        spec = credits[number]
        assert ship["舰名"] == spec["name"] and ship["舰种"] == spec["role"]
    meshes = list(parts(ship))
    lo = np.min([v.min(axis=0) for v, _, _ in meshes], axis=0)
    hi = np.max([v.max(axis=0) for v, _, _ in meshes], axis=0)
    center = (hi + lo) * 0.5
    extent = (hi - lo).max()
    grid = {"01": 1300, "24": 1850, "26": 1850, "25": 2250, "27": 2250}.get(number, 3200)
    vertices, triangles, paints = [], [], []
    offset = 0
    original = 0
    for xyz, faces, colors in meshes:
        original += len(faces)
        v, f, c = simplify((xyz - center) / extent, faces, colors, grid)
        vertices.append(np.rint(v * 64000).astype("<i2"))
        triangles.append(f.astype("<i4") + offset)
        paints.append(c)
        offset += len(v)
    xyz = np.concatenate(vertices)
    indices = np.concatenate(triangles)
    colors = np.concatenate(paints)
    # Header, component-wise vertex deltas, index deltas and planar RGBA (A = lamp flag).
    payload = struct.pack("<II", len(xyz), len(indices))
    payload += np.diff(xyz.T, axis=1, prepend=np.zeros((3, 1), "<i2")).tobytes()
    delta = np.diff(indices.ravel(), prepend=np.zeros(1, "<i4"))
    payload += delta.view("u1").reshape(-1, 4).T.tobytes()
    payload += colors.T.tobytes()
    encoded = base64.b64encode(gzip.compress(payload, compresslevel=5, mtime=0)).decode("ascii")
    # Classic scripts can be loaded on demand even from a file:// checkout.
    (output / f"{number}.js").write_text(
        f'document.currentScript.mesh="{encoded}";\n', encoding="ascii", newline="\n"
    )
    print("HULL", number, original, len(indices), len(encoded), "bytes", hi - lo, flush=True)


wanted = sys.argv[sys.argv.index("--") + 1:]
for i, (name, *_) in enumerate(objects, 1):
    key = f"{i:02}"
    if not wanted or key in wanted:
        export(key, scene.objects[name])
