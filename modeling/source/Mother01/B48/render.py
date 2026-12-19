from pathlib import Path
import bpy as b,sys,time
d=Path(__file__).resolve().parent;s=b.context.scene
sys.path.insert(0,str(d.parent/'B47'))
from shoot import setup
setup()
preset=sys.argv[sys.argv.index('--')+1]
preview=preset=='test'
still=preset=='still'
s.render.resolution_x=1920 if still else 1280
s.render.resolution_y=s.render.resolution_x*9//16
s.render.image_settings.compression=18
s.cycles.max_bounces=3;s.cycles.samples=18 if still else 7 if preview else 9
s.cycles.use_denoising=True
folder=d/preset;folder.mkdir(exist_ok=True)
ids=[1,132,21,158,54,97,192,110] if preview else [1,132,22,154] if still else list(range(1,193))
for f in ids:
    name=folder/f'{f:04d}.png'
    if name.exists() and not (preview or still):continue
    s.frame_set(f);t=time.time()
    assert s.camera.name==('B48 双层顺序灯' if f<=96 else 'B48 右舷尾灯'),s.camera.name
    s.render.filepath=str(name)
    b.ops.render.render(write_still=True)
    print('Frame',f,round(time.time()-t,2),flush=True)
