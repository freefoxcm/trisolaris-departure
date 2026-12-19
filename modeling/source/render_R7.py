import bpy as b,json,math,numpy as np,itertools
from pathlib import Path
from mathutils import Vector,Matrix
from math import radians
s=b.context.scene;s.frame_set(820);O=b.data.objects
roster=json.loads(Path('R7-roster-pre.json').read_text(encoding='utf8'))
ships=[O[v['object']] for v in roster.values()];centre=ships[0].matrix_world.translation.copy();S=5000.
xyz={}

def setpair(k,x,y,z):
 xyz[k]=[x,y,z]
 xyz[roster[k]['opposite']]=[-x,y,z]
setpair('03',620,-60,-55);setpair('11',1100,140,-55)
setpair('24',800,500,0);setpair('02',1100,820,55);setpair('05',620,1020,55)
setpair('20',1420,500,0)
setpair('22',605,1380,60)

for k,p in xyz.items():
 o=O[roster[k]['object']];o.location=p
 roster[k]['offsetKm']=[int(x*5) for x in p]
roster['01']['design']='弧光'
roster['25']['sourceId']='08'
for k in ('01','24'):
 o=O[roster[k]['object']]
 for m in {m for a in [o]+list(o.children) if a.type=='MESH' for m in a.data.materials if m and m.node_tree}:
  for n in m.node_tree.nodes:
   if n.type in ['AMBIENT_OCCLUSION','BUMP'] and not n.inputs['Distance'].is_linked:n.inputs['Distance'].default_value*=S
b.data.orphans_purge(do_recursive=True)
for lib in list(b.data.libraries):
 if not lib.users_id:b.data.libraries.remove(lib)
for bank in [b.data.meshes,b.data.materials,b.data.lights,b.data.curves,b.data.node_groups,b.data.collections,b.data.fonts]:
 for old in list(bank):
  if not old.library_weak_reference:continue
  label=old.name;new=old.copy();old.user_remap(new)
  if not isinstance(old,b.types.VectorFont):old.name='Temp '+label;new.name=label
  if old.use_fake_user:old.use_fake_user=False
b.data.orphans_purge(do_recursive=True)

print('Links',set(b.utils.blend_paths()),len(b.data.libraries),flush=True)
assert not b.utils.blend_paths() and not b.data.libraries
s.frame_set(820)
b.context.view_layer.update()
Path('R7-roster.json').write_text(json.dumps(dict(count=25,active=roster,vacant={}),ensure_ascii=False,indent=2),encoding='utf8')
cache=np.load('R7-points.npz')
shippts=[cache[k]+np.array(o.location) for k,o in zip(roster,ships)]
from bpy_extras.object_utils import world_to_camera_view
from math import radians,cos,sin

assert not b.utils.blend_paths()
basecam=s.camera
original_blur=s.render.use_motion_blur
def configure():
 p=b.context.preferences.addons['cycles'].preferences
 try:
  p.compute_device_type='OPTIX'
  devices=p.get_devices_for_type('OPTIX')
  for device in devices:device.use=device.type=='OPTIX'
  if any(device.type=='OPTIX' for device in devices):s.cycles.device='GPU'
 except Exception as err:print(str(err))
 s.render.use_persistent_data=True
 s.render.use_motion_blur=False;s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
 s.cycles.samples=32;s.cycles.use_denoising=True;s.cycles.adaptive_threshold=.025;s.cycles.adaptive_min_samples=10
 s.render.image_settings.file_format='PNG'
shots=[]

boxes=[(p.min(0),p.max(0)) for p in shippts]
for (a,h),(c,d) in itertools.combinations(boxes,2):
 assert np.maximum(a-d,c-h).max()>20
positions=[[o.name,*[round(v*5) for v in o.location]] for o in ships]
Path('positions-R7.json').write_text(json.dumps(positions))
target=Vector((0,440,0))
for name,az,el,rr,r in [('Stern',-90,30,0,5700),('Bow',90,46,0,5700),('Angle',-60,31,0,5700)]:
 cam=b.data.cameras.new('R7 '+name);ob=O.new('R7 '+name,cam)
 s.collection.objects.link(ob);cam.clip_start=1000;cam.clip_end=2.2e8
 cam.sensor_width=36;cam.sensor_fit='HORIZONTAL';cam.dof.use_dof=False;ob.rotation_mode='QUATERNION'
 a,e,t=map(radians,(az,el,rr))
 d=Vector((cos(a)*cos(e),sin(a)*cos(e),sin(e)));x=Vector((-sin(a),cos(a),0));y=d.cross(x)
 U=x*cos(t)+y*sin(t);V=-x*sin(t)+y*cos(t)
 ob.rotation_quaternion=Matrix([U,V,d]).transposed().to_quaternion()
 ob.location=centre+(target+d*r)*S
 b.context.view_layer.update()
 rel=[(q-np.array((ob.location-centre)/S))@np.array(ob.rotation_quaternion.to_matrix()) for q in shippts]
 assert max(z[:,2].max() for z in rel)<0
 points=[-z[:,:2]/z[:,2:] for z in rel]
 p=np.concatenate(points)
 low=p.min(0);high=p.max(0);off=(low+high)*.5
 if name!='Angle':off[0]=0.
 scale=min(np.array([1670,910])/(high-low))
 cam.lens=scale*36/1920;cam.shift_x=off[0]*scale/1920;cam.shift_y=off[1]*scale/1920
 b.context.view_layer.update()
 info={'file':'R7-Fleet-'+name+'.png','frame':820,'lens':cam.lens,'shift':[cam.shift_x,cam.shift_y],'position':list(ob.location),'rotation':list(ob.rotation_quaternion),'fleet':[]}
 dirs=np.stack([np.cos(np.arange(90)*np.pi/90),np.sin(np.arange(90)*np.pi/90)])
 extrema=[]
 for idx,q in enumerate(points):
  pix=(q-off)*np.array([scale,-scale])+[960,540]
  lo=pix.min(0);hi=pix.max(0)
  assert np.all(lo>[45,51]) and np.all(hi<[1875,1029]),(idx,lo,hi)
  world=centre+Vector(shippts[idx][0])*S
  pt=world_to_camera_view(s,ob,world)
  assert np.linalg.norm(np.array([pt.x*1920,(1-pt.y)*1080])-pix[0])<.1
  bounds=np.stack((lo,hi)).round(2).tolist()
  info['fleet'].append({'id':'%02d'%(idx+1),'name':ships[idx].name,'bbox':bounds})
  a0=[];a1=[]
  for batch in np.array_split(pix,max(1,len(pix)//6000)):
   u=batch@dirs;a0.append(u.min(0));a1.append(u.max(0))
  extrema.append([np.min(a0,0),np.max(a1,0)])
 gaps=sorted((float(np.maximum(aa-dd,cc-bb).max()),i+1,j+1) for i,(aa,bb) in enumerate(extrema) for j,(cc,dd) in enumerate(extrema) if j>i)
 print('FLEET',name,'smallest gaps',gaps[:6],flush=True)
 info['nearest']=gaps[:6]
 Path(info['file'].replace('.png','.json')).write_text(json.dumps(info,indent=2))

 assert gaps[0][0]>5
 shots.append((ob,info))
s.camera=basecam
for scr in b.data.screens:
 for a in scr.areas:
  if a.type=='VIEW_3D':
   view=a.spaces.active;view.use_local_camera=True;view.camera=shots[0][0];view.region_3d.view_perspective='CAMERA';view.overlay.show_overlays=False
s['审核机位']='R7 Stern / R7 Bow / R7 Angle'
assert not Path('Keel-R7.blend').exists()
b.ops.wm.save_as_mainfile(filepath=str(Path('Keel-R7.blend').resolve()),copy=True,compress=True)
configure()
for ob,info in shots:
 s.camera=ob
 s.render.filepath=str(Path(info['file']).resolve())
 if not Path(info['file']).exists():'model-only' not in __import__('sys').argv and b.ops.render.render(write_still=True)
 print('DONE',info['file'],flush=True)
