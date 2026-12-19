"""Production history only. Input is the unreleased B51 scene, not the finished B52."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from mechanics import *
from arm import arm

assert v == "B51"
arm()
if fleet:
    from systems import systems
    from views import append

    systems()
    append()
s.name = "B52 · 舰队 / 轮值" if fleet else "B52 · 天权 / 检修结束"
s["舰队修订"] = "B52"
rd.filepath = "//B52-Fleet/" if fleet else "//B52-Deck/"
s.frame_set(1730 if fleet else 1)
b.context.view_layer.update()
p = d / Path(b.data.filepath).name.replace("B51", "B52")
assert p.parent.name == "B52" and p != Path(b.data.filepath)
if p.exists():
    raise FileExistsError(p)
b.ops.wm.save_as_mainfile(filepath=str(p), compress=True, relative_remap=False)
print("SAVE", p, flush=True)
