import bpy as b,sys
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from camera import gpu
gpu();s=b.context.scene;lift=b.context.view_layer.objects.active
s.frame_set(268);s.timeline_markers.clear();s.render.use_motion_blur=False;s.render.use_persistent_data=True
s.render.resolution_x=1600;s.render.resolution_y=900;s.cycles.samples=20
cams=[('Deck','甲板 / 两舷',72),('Lower','甲板 / 井口',30),('Inside','机库 / 观察廊',30),('Hero','03 · 近地轨道',72),('Detail','甲板 / 舷侧',72)]
for label,cam,z in cams:
 if label not in sys.argv:continue
 lift.location.z=z;b.context.view_layer.update();s.camera=s.objects[cam]
 s.render.filepath=str(D/('Layout-'+label+'.png'))
 b.ops.render.render(write_still=True)
