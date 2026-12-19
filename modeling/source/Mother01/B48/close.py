from pathlib import Path
import bpy as b,sys
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parent/'B47'))
from shoot import setup,s
setup();s.render.resolution_x=1280;s.render.resolution_y=720
s.render.image_settings.compression=18
s.cycles.max_bounces=3;s.cycles.samples=9
s.frame_start=97;s.frame_end=192
s.frame_set(97)
assert s.camera.name=='B48 右舷尾灯'
s.render.filepath=str(d/'frames'/'####.png')
s.render.use_overwrite=False
s.render.use_placeholder=False
b.ops.render.render(animation=True)
