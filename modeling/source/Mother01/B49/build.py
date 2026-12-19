import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mother import *
assert b.data.filepath.endswith('B48.blend')
before=s.frame_current
service();lights()
if fleet:
    from refit import *
    watch();vigil();relay()
s.frame_set(before)
s['舰队修订']='B49 / P0'
s.render.filepath='//B49-Preview/' if not fleet else '//B49-Fleet/'
b.context.preferences.filepaths.save_version=0
file=d/Path(b.data.filepath).name.replace('B48','B49')
assert file.resolve()!=Path(b.data.filepath).resolve()
b.ops.wm.save_as_mainfile(filepath=str(file),compress=True,relative_remap=False)
