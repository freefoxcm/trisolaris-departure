from pathlib import Path
import sys
D=Path(__file__).parent
sys.path.insert(0,str(D))
from effects import *
args=sys.argv[sys.argv.index('--')+1:]
rev=int(args[0]);fleet='fleet' in args;release='save' in args
s=b.context.scene
apply_all(s,fleet)
if not fleet:
 s.name='R6 · 三型攻击舰 · 动态光效'
 s.camera=s.objects['08 · 流光']
 for ob in b.context.selected_objects:ob.select_set(False)
 first=next(ob for ob in s.objects if ob.type=='EMPTY' and ob.get('舰号')=='08')
 b.context.view_layer.objects.active=first;first.select_set(True)
 for frame,label in [(758,'流光 · 起点'),(797,'流光 · 舰体中段'),(836,'流光 · 前段')]:
  s.timeline_markers.new(label,frame=frame)
 for scr in b.data.screens:
  for area in scr.areas:
   if area.type=='VIEW_3D':
    v=area.spaces.active;v.camera=s.camera;v.region_3d.view_location=first.location;v.region_3d.view_rotation=s.camera.rotation_quaternion;v.region_3d.view_perspective='CAMERA';v.overlay.show_overlays=False
 s['机位说明']='每舰四部相机。检查和流光在舰首侧，反向在舰尾侧，腹侧便于查看底部。'
 s.cycles.samples=96
 for n in s.compositing_node_group.nodes:
  if n.type=='GLARE':n.inputs['Strength'].default_value=.26;n.inputs['Threshold'].default_value=2.31
else:s['修订']='R6 · 六艘攻击舰动态灯光'
if release:
 assert not b.utils.blend_paths()
 b.ops.wm.save_as_mainfile(filepath=str(D/('Keel-R6.blend' if fleet else 'Triad-R6.blend')),copy=True,compress=True)
gpu(s);s.render.use_motion_blur=False
s.render.image_settings.file_format='PNG';s.render.resolution_percentage=100
s.cycles.samples=24 if not release else 48;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_min_samples=12;s.cycles.adaptive_threshold=.029;s.cycles.use_denoising=True
s.cycles.max_bounces=5
if 'dry' in args:
 print('Saved without rendering')
elif fleet:
 s.camera=s.objects['R3 Angle']
 s.render.filepath=str(D/'Fleet.png')
 b.ops.render.render(write_still=True)
else:
 dest=D/f'r{rev}';dest.mkdir(exist_ok=True)
 for j,(k,view,f) in enumerate(([('17','检查',820),('16','检查',820),('23','检查',820)] if rev==7 else [('08','流光',820),('15','检查',820),('22','流光',820)])):
  s.frame_set(f);s.camera=s.objects[k+' · '+view]
  s.render.filepath=str(dest/('ABC'[j]+'.png'))
  b.ops.render.render(write_still=True)
