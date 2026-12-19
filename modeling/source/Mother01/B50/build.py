from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).parent))
from smallships import *
from attack import attack
from cargo import cargo
args=sys.argv[sys.argv.index('--')+1:]
dry='check' in args
assert b.data.filepath.endswith('B49.blend') and s['B49 转运引导']==0
if not dry:
    from wear import mother
    mother()
if fleet:
    for key in sorted(fleetmap):
        action=escort if key in esc else scanner if key in ['06','07'] else attack if key in service else cargo if key in ['09','10','18','19'] else None
        if action:
            print('Building',key,flush=True);action(key);hull.cache_clear()
s.frame_set(1730 if fleet else 126)
if not dry:
    s['舰队修订']='B50 / P1'
    s.frame_set(1730 if fleet else 1)
    s.render.filepath='//B50-Fleet/' if fleet else '//B50-Preview/'
    b.context.preferences.filepaths.save_version=0
    p=d/Path(b.data.filepath).name.replace('B49','B50')
    assert p.parent.name=='B50' and p!=Path(b.data.filepath)
    b.ops.wm.save_as_mainfile(filepath=str(p),compress=True,relative_remap=False)
print('Finished',len([q for q in s.objects if q.name.startswith('B50')]),flush=True)
