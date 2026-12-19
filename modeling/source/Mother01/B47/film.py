from pathlib import Path
import sys,time
d=Path(__file__).parent;sys.path.insert(0,str(d))
from shoot import *
setup()
s.camera=next(x for x in s.objects if x.name.startswith('B47 V '))
s.render.resolution_x=1280;s.render.resolution_y=720
s.render.image_settings.compression=8
s.cycles.samples=9
s.cycles.max_bounces=3
s.cycles.use_adaptive_sampling=False
s.render.use_motion_blur=True
s.render.motion_blur_shutter=.5
folder=d/'frames';folder.mkdir(exist_ok=True)
for f in [1,48,96]+[i for i in range(2,96) if i!=48]:
    name=folder/f'{f:04d}.png'
    if name.is_file():continue
    s.frame_set(f)
    s.render.filepath=str(name)
    t0=time.time()
    b.ops.render.render(write_still=True)
    print(f,round(time.time()-t0,2),flush=True)
