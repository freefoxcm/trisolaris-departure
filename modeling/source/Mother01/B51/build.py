import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from grade51 import *
from camera51 import *
assert v=='B50' and s['B49 转运引导']==0
s.frame_set(1730 if fleet else 1)
grade()
cams=passes() if fleet else [deck()]
s.frame_set(1730 if fleet else 1)
b.context.view_layer.update()
assert all(m.camera for m in s.timeline_markers)
assert len(s.timeline_markers)==(11 if fleet else 2)
print('CAM',s.camera.name,s.frame_end,flush=True)
if 'save' in args:
    b.context.preferences.filepaths.save_version=0
    dest=d/Path(b.data.filepath).name.replace('B50','B51')
    assert dest.parent.name=='B51' and dest!=Path(b.data.filepath)
    b.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
if 'try' in args:
    from film import setup,shot
    setup(800,6)
    for f in [97,126,151,174,192,54]:shot('try',f)
