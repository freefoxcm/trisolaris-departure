from pathlib import Path
import sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from surface import *
from yard import Vessel
rev=int(sys.argv[sys.argv.index('--')+1]);release='release' in sys.argv
R=D/f'r{rev}';R.mkdir(exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;s.name='三体舰队 · 三型攻击舰'
s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
gpu(s)
s.cycles.samples=28;s.cycles.use_denoising=True;s.cycles.max_bounces=5
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.cycles.pixel_filter_type='BLACKMAN_HARRIS';s.cycles.filter_width=2.17;s.cycles.sample_clamp_direct=8.;s.cycles.sample_clamp_indirect=2.41;s.cycles.blur_glossy=1.31
s.render.fps=24;s.render.use_motion_blur=True;s.render.motion_blur_shutter=.38
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.image_settings.color_depth='8'
s.render.film_transparent=False
s.view_settings.look='AgX - Medium High Contrast'
rig(s)
mats=palette()
fleet=[]
names=['烬脊','双港','垂翼']
ids=[['08','17'],['15','16'],['22','23']]
def camera(label,points,center,i,u):
 p,rot,lens,cx,cy=fit(i,u,points)
 data=b.data.cameras.new(label);cam=b.data.objects.new(label,data);s.collection.objects.link(cam)
 apply(cam,(p+center,rot,lens,cx,cy))
 data.clip_start=.25;data.clip_end=1.8e7
 data.dof.use_dof=True;data.dof.focus_distance=p.length-29
 data.dof.aperture_fstop=1.45;data.dof.aperture_blades=9
 return cam
def make(i,t):
 serial=ids[i][t]
 col=b.data.collections.new(serial+'   /   '+names[i]);s.collection.children.link(col)
 root=b.data.objects.new(serial+'   ·   '+names[i]+'级',None);col.objects.link(root)
 root['舰号']=serial;root['舰级']=names[i];root['舰种']='攻击舰'
 origin=V(((i-1)*1740.,(t-.5)*1330.,0))
 root.location=origin
 root['舰首方向']='+Y'
 if i==1:root['构型']='舰首左右独立武器单元 · 单体舰尾推进器'
 ship=Vessel(i,t,serial,col,mats)
 objs=ship.run()
 from contact import check
 fixes=check(serial,objs)
 if fixes:
  ship.batch('饰面固定件')
  for p,q,n,r in fixes:
   if (p-q).length>.001:ship.tube(p,q,r,'cobalt',8)
  ship.batch()
 pts=[]
 for o in objs:
  a=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',a)
  pts.append(a.reshape(-1,3))
  o.parent=root
 pts=np.concatenate(pts)
 root['外廓尺寸_米']=[round(float(x),3) for x in np.ptp(pts,axis=0)]
 root['分件数']=len(objs)
 root['面数']=sum(len(ob.data.polygons) for ob in objs)
 print(serial,'components',len(objs),'faces',sum(len(o.data.polygons) for o in objs),'extents',np.ptp(pts,axis=0),flush=True)
 cam=camera(serial+' · 检查',pts,origin,i,(2 if rev in (2,4) and i==1 else 3 if rev in (6,7) else [.41,.35,.427][i]) if not release else [.41,.35,.427][i])
 if release:
  camera(serial+' · 反向',pts,origin,i,2)
  camera(serial+' · 腹侧',pts,origin,i,3)
 fleet.append((root,col,cam,pts))
for t in range(2 if release else 1):
 for i in range(3):make(i,1 if not release and rev in [2,4,6,8] else t)
b.context.view_layer.update()
s.camera=fleet[1][2]
if release:
 s.cycles.samples=96
 s['单位说明']='分件模型采用米制。编队工程沿用 Keel-R3 的相对尺寸。'
 s['机位说明']='每舰均设检查、反向、腹侧三部相机。选中相机后按 Ctrl + 小键盘 0 切换。'
 info={o['舰号']:dict(name=o['舰级'],bounds=list(o['外廓尺寸_米']),parts=o['分件数'],faces=o['面数']) for o,col,cam,pts in fleet}
 (D/'catalog.json').write_text(json.dumps(info,indent=2,ensure_ascii=False),encoding='utf8')
 for obj in b.context.selected_objects:obj.select_set(False)
 b.context.view_layer.objects.active=fleet[1][0];fleet[1][0].select_set(True)
 assert not b.utils.blend_paths()
 for scr in b.data.screens:
  for a in scr.areas:
   if a.type=='VIEW_3D':
    sp=a.spaces.active;sp.camera=s.camera;sp.clip_end=2e7;sp.clip_start=.21;sp.overlay.show_overlays=False;sp.region_3d.view_location=fleet[1][0].location;sp.region_3d.view_distance=241.;sp.region_3d.view_rotation=s.camera.rotation_quaternion;sp.region_3d.view_perspective='CAMERA';sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True
 b.ops.wm.save_as_mainfile(filepath=str(D/'Triad-R5.blend'),copy=True,compress=True)
if not release or 'stills' in sys.argv:
 s.cycles.samples=80 if release else 28
 s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.022;s.cycles.adaptive_min_samples=20
 for j,(o,c,cam,pts) in enumerate(fleet[:3]):
  s.camera=cam
  s.render.filepath=str(R/('ABC'[j]+'.png'))
  b.ops.render.render(write_still=True)
