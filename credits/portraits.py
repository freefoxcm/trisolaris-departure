"""Render single-ship plates from the B52 fleet in a disposable Blender session."""

import sys, math, json
from pathlib import Path
import numpy as np
import bpy as b
from mathutils import Vector

here = Path(__file__).resolve().parent
root = here.parent
sys.path.insert(0, str(root / "Mother01/B52"))
from film import setup, ships, s, rd, cy, args

draft = "draft" in args
archive = "archive" in args
folder = root / "work/portraits-draft" if draft else root / "work/portraits"
if archive:
    revision = Path(b.data.filepath).stem.split("-")[-1]
    if revision not in {"R8", "B48", "B52"}:
        raise ValueError("Expected an R8, B48 or B52 fleet file")
    folder = root / "work" / "archive" / revision
folder.mkdir(parents=True, exist_ok=True)
setup(840 if draft else 1680, 6 if draft else 48)
rd.resolution_y = 540 if draft else 1080
if archive:
    # All hulls use the credit aspect ratio. Keep the full-size plates separate.
    rd.resolution_x, rd.resolution_y = 1232, 792
    rd.image_settings.file_format = "WEBP"
    rd.image_settings.quality = 94
    cy.samples = 16
rd.use_stamp = False
rd.use_stamp_filename = False
rd.use_motion_blur = False
rd.use_compositing = False
cy.volume_step_rate = 2.0
cy.use_adaptive_sampling = True
cy.adaptive_min_samples = 4 if draft else 12
cy.adaptive_threshold = 0.018
cy.seed = 57
rd.film_transparent = False
s.timeline_markers.clear()
s.frame_set(2110)
cam = b.data.objects.new("Portrait", b.data.cameras.new("Portrait"))
s.collection.objects.link(cam)
s.camera = cam
cam.data.clip_end = 50000
if archive and revision == "R8":
    # The pre-metric scene uses much larger world coordinates.
    cam.data.clip_start = 1000
    cam.data.clip_end = 900000000
cam.data.sensor_fit = "HORIZONTAL"
cam.data.sensor_width = 36
parts = {
    k: [
        p
        for p in [r, *r.children_recursive]
        if not p.hide_render
        and p.type in ("MESH", "CURVE", "LIGHT", "VOLUME", "FONT")
        and not (p.type == "LIGHT" and p.data.type == "SUN")
    ]
    for k, r in ships.items()
}
for o in s.objects:
    if o.type not in ("CAMERA", "EMPTY") and not (o.type == "LIGHT" and o.data.type == "SUN"):
        o.hide_render = True
    if o.type == "LIGHT" and o.data.type == "SUN" and not o.hide_render:
        print("SUN", o.name, o.data.energy, tuple(o.matrix_world.to_quaternion() @ Vector((0, 0, 1))))


def rim(name, axis, color, power):
    light = b.data.lights.new(name, "SUN")
    light.energy = power
    light.color = color
    light.angle = math.radians(5)
    ob = b.data.objects.new(name, light)
    ob.rotation_euler = (-Vector(axis)).to_track_quat("-Z", "Y").to_euler()
    s.collection.objects.link(ob)


s.objects["Sun"].data.energy = 5.5
rim("Backlight", (-1, 0.08, 0.42), (0.46, 0.70, 1), 6.1)
rim("Edge", (0.1, -0.86, 0.38), (1, 0.78, 0.55), 2.1)
rim("Keel", (0.16, 0.5, -1), (0.29, 0.50, 1), 0.75)
# right azimuth from bow, elevation, focal length, crop fraction, optical offset
views = {
    "06": (56, 24, 52, 0.72, 0),
    "20": (42, 14, 62, 0.80, 0),
    "14": (33, 23, 56, 0.78, 0),
    "10": (53, 19, 64, 0.77, -35),
    "27": (39, 22, 77, 0.81, 0),
    "22": (38, 16, 58, 0.79, 0),
    "15": (44, 24, 54, 0.79, 0),
    "08": (48, 25, 55, 0.82, -24),
    "24": (48, 17, 64, 0.83, 0),
    "01": (46, 19, 58, 0.87, 0),
}
if archive:
    # Use the same camera for sister ships, but keep separate geometry and hull numbers.
    for source, siblings in {
        "14": "02 03 04 05 11 12 13",
        "06": "07",
        "08": "17",
        "10": "09 18 19",
        "15": "16",
        "20": "21",
        "22": "23",
        "24": "26",
        "27": "25",
    }.items():
        for number in siblings.split():
            views[number] = views[source]
    assert set(views) == set(ships)
prev = []
for k, (az, el, lens, fill, offset) in views.items():
    if len(args) > 1 and k not in args:
        continue
    for o in prev:
        o.hide_render = True
    prev = parts[k]
    for o in prev:
        o.hide_render = False
    b.context.view_layer.update()
    r = ships[k]
    a, e = map(math.radians, (az, el))
    axis = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
    q = r.matrix_world.to_quaternion() @ (-axis).to_track_quat("-Z", "Y")
    pos = r.matrix_world.translation
    pts = []
    for o in prev:
        if o.type != "MESH" or any(x in o.name for x in ("体积尾焰", "尾流", "喷流")):
            continue
        v = np.empty(len(o.data.vertices) * 3, "f")
        o.data.vertices.foreach_get("co", v)
        m = np.array(o.matrix_world)
        pts.append(
            (v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3] - np.array(pos)) @ np.array(q.to_matrix())
        )
    p = np.concatenate(pts)
    center = (p.min(0) + p.max(0)) / 2
    cam.data.lens = lens
    f = 1680 * lens / 36
    for _ in range(5):
        v = p - center
        dist = max(
            (v[:, 2] + abs(v[:, i]) * f * 2 / (fill * n)).max() for i, n in enumerate((1680, 1080))
        )
        xy = v[:, :2] * f / (dist - v[:, 2:])
        center[:2] += (xy.max(0) + xy.min(0)) * 0.5 * dist / f
    cam.location = pos + q @ Vector(center + [offset * dist / f, -36 * dist / f, dist])
    cam.rotation_euler = q.to_euler()
    rd.filepath = str(folder / (k + (".webp" if archive else ".png")))
    print(
        "SHIP",
        k,
        r.name,
        r.get("舰种"),
        r.get("舰名"),
        tuple(np.round(xy.ptp(0) if hasattr(xy, "ptp") else np.ptp(xy, axis=0))),
        flush=True,
    )
    b.ops.render.render(write_still=True)
