"""Reopen a built or released B52 fleet and record geometry totals per hull."""
import json
from pathlib import Path
import sys

import bpy

scene = bpy.context.scene
catalog = json.loads(Path("credits.json").read_text(encoding="utf8"))
named = {row["id"]: row for row in catalog}
roots = {str(obj["舰号"]).zfill(2): obj for obj in scene.objects["Mothership"].parent.children
         if obj.type == "MESH"}
assert set(roots) == {f"{i:02}" for i in range(1, 28)}
assert len(named) == 10
assert not bpy.data.libraries and scene.frame_end == 2580
assert sum(bool(i.packed_file) for i in bpy.data.images) == 6
rows = {}
for key, hull in sorted(roots.items()):
    if key in named:
        ref = named[key]
        assert (hull.name, hull["舰种"], hull["舰名"]) == (ref["object"], ref["role"], ref["name"])
    else:
        assert not hull.get("舰名"), key
    meshes = [o.data for o in [hull, *hull.children_recursive] if o.type == "MESH"]
    rows[key] = dict(object=hull.name, role=hull["舰种"], name=hull.get("舰名", ""),
                     meshes=len(meshes), vertices=sum(len(m.vertices) for m in meshes),
                     faces=sum(len(m.polygons) for m in meshes))
    assert rows[key]["faces"] > 0
for frame in (1, 131, 1730, 2110, 2245, 2496, 2580):
    scene.frame_set(frame)
    assert scene.camera is not None
report = Path("release-report.json" if "release" in sys.argv else "rebuild-report.json")
report.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
print("OK", len(roots), "hulls,", sum(r["faces"] for r in rows.values()), "polygons at source resolution")
