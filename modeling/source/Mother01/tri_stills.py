import bpy as b,sys
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from camera import gpu
gpu();s=b.context.scene
L=sorted(list(b.data.collections['01  /  升降台 · 选中后 G Z'].objects),key=lambda v:v.name)
s.frame_set(268);s.timeline_markers.clear();s.render.use_motion_blur=False;s.render.use_persistent_data=True
s.render.resolution_x=1600;s.render.resolution_y=900;s.cycles.samples=20
cams=[('Deck','甲板 / 两舷',(72,72,72)),('Lower','机库 / 三井俯视',(48,30,72)),('Inside','机库 / 沿中线望向前台',(30,30,30)),('Forward','甲板 / 前台特写',(72,30,48))]
for label,cam,heights in cams:
 if label not in sys.argv:continue
 for item,z in zip(L,heights):item.location.z=z
 b.context.view_layer.update();s.camera=s.objects[cam]
 s.render.filepath=str(D/('Triple-'+label+'.png'))
 b.ops.render.render(write_still=True)
