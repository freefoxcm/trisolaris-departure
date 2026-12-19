"""Give the rebuilt B52 fleet the labels used by the final 20-second credits."""
import json
from pathlib import Path

import bpy

scene = bpy.context.scene
roots = {str(o["舰号"]).zfill(2): o for o in scene.objects["Mothership"].parent.children
         if o.type == "MESH"}
assert set(roots) == {f"{i:02}" for i in range(1, 28)}
assert not bpy.data.libraries
catalog = json.loads(Path("credits.json").read_text(encoding="utf8"))
for hull in roots.values():
    if "舰名" in hull:
        del hull["舰名"]
for entry in catalog:
    hull = roots[entry["id"]]
    assert hull.name == entry["object"]
    hull["舰名"], hull["舰种"] = entry["name"], entry["role"]
roots["26"]["舰种"] = "战列舰"
roots["21"]["舰种"] = "行星轨道炮"

for block in list(bpy.data.texts):
    bpy.data.texts.remove(block)
notes = bpy.data.texts.new("00 · 三体舰队 · 启航")
notes.write("B52 / 27 艘 · 成片片尾顺序\n" + "\n".join(
    f"{d['id']}  {d['role']} · {d['name']}    {d['object']}" for d in catalog))
labels = {"晨界": "天权", "望舒": "天璇", "战略舰": "战列舰", "预警舰": "行星轨道炮",
          "垂翼级": "星戟型", "双港级": "开阳型", "弧光": "天权", "垂翼": "星戟", "双港": "开阳"}


def update(value):
    for old, new in labels.items():
        value = value.replace(old, new)
    return value


for bank in ("objects", "meshes", "materials", "scenes", "collections", "actions", "lights",
             "cameras", "curves", "worlds", "node_groups", "images"):
    for item in getattr(bpy.data, bank):
        if update(item.name) != item.name:
            item.name = update(item.name)
        for k, v in list(item.items()):
            if isinstance(v, str) and update(v) != v:
                item[k] = update(v)
for marker in scene.timeline_markers:
    marker.name = update(marker.name)
for image in bpy.data.images:
    if image.source == "FILE":
        assert image.packed_file, image.name
        image.filepath = "//textures/" + Path(image.filepath).name
assert scene.frame_end == 2580 and sum(bool(i.packed_file) for i in bpy.data.images) == 6
scene.render.filepath = "//renders/"
bpy.ops.wm.save_as_mainfile(filepath=str(Path("Keel-R11-B52.blend").resolve()),
                            compress=True, relative_remap=False, copy=True)
