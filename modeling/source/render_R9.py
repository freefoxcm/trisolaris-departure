import bpy as b,json,math,numpy as np,itertools
from pathlib import Path
from mathutils import Vector,Matrix
s=b.context.scene;O=s.objects;s.frame_set(820)
S=5000;centre=O['Mothership'].matrix_world.translation.copy()
roster=json.loads(Path('R8-roster.json').read_text(encoding='utf8'))['active']
ships=[O[r['object']] for r in roster.values()]
seen=set();lights=set()
for k in ('24','26'):
 o=O[roster[k]['object']]
 assert all(abs(x-3)<1e-6 for x in o.scale)
 o.scale=(2.1,)*3;o['相对原型倍率']=2.1
 roster[k]['scaleFromR7']=2.1
 for a in [o]+list(o.children_recursive):
  if a.type=='LIGHT' and a.data not in lights:
   d=a.data;lights.add(d);d.energy*=.49
   if d.type=='AREA':
    d.size*=.7
    if d.shape in ['RECTANGLE','ELLIPSE']:d.size_y*=.7
   elif d.type!='SUN':d.shadow_soft_size*=.7
   if d.use_custom_distance:d.cutoff_distance*=.7
  if a.type!='MESH':continue
  for m in a.data.materials:
   if not m or not m.node_tree or m in seen:continue
   seen.add(m)
   for n in list(m.node_tree.nodes):
    if n.type not in ['PRINCIPLED_VOLUME','VOLUME_SCATTER','VOLUME_ABSORPTION']:continue
    for name in ['Density','Emission Strength']:
     if name not in n.inputs:continue
     inp=n.inputs[name]
     if inp.is_linked:
      mul=inp.links[0].from_node
      assert mul.type=='MATH' and mul.operation=='MULTIPLY' and not mul.inputs[1].is_linked
      mul.inputs[1].default_value/=.7
     else:inp.default_value/=.7
s['修订']='R9 · 望舒舰长校准';s['修订说明']='两艘望舒舰长约为母舰的 93.3%，不计推进尾焰。原编队舰位保持不变。'
s.frame_set(820);b.context.view_layer.update()
Path('R9-roster.json').write_text(json.dumps(dict(count=27,active=roster,vacant={}),ensure_ascii=False,indent=2),encoding='utf8')
cache=np.load('R7-points.npz')
shippts=[cache[{'26':'24','27':'25'}.get(k,k)]*o.scale.x+np.array(o.location) for k,o in zip(roster,ships)]
from bpy_extras.object_utils import world_to_camera_view
from math import radians,cos,sin

assert not b.utils.blend_paths()
basecam=s.camera
original_blur=s.render.use_motion_blur
def configure():
 p=b.context.preferences.addons['cycles'].preferences
 try:
  p.compute_device_type='CUDA'
  devices=p.get_devices_for_type('CUDA')
  for device in devices:device.use=device.type=='CUDA'
  if any(device.type=='CUDA' for device in devices):s.cycles.device='GPU'
 except Exception as err:print(str(err))
 s.render.use_persistent_data=True
 s.render.use_motion_blur=False;s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
 s.cycles.samples=28;s.cycles.use_denoising=True;s.cycles.adaptive_threshold=.025;s.cycles.adaptive_min_samples=10
 s.render.image_settings.file_format='PNG'
shots=[]

boxes=[(p.min(0),p.max(0)) for p in shippts]
for (a,h),(c,d) in itertools.combinations(boxes,2):
 assert np.maximum(a-d,c-h).max()>20
positions=[[o.name,*[round(v*5) for v in o.location]] for o in ships]
Path('positions-R9.json').write_text(json.dumps(positions))
for name in ['Stern','Angle','Bow']:
 ob=O['R8 '+name];cam=ob.data;ob.name=cam.name='R9 '+name
 rel=[(q-np.array((ob.location-centre)/S))@np.array(ob.rotation_quaternion.to_matrix()) for q in shippts]
 assert max(z[:,2].max() for z in rel)<0
 points=[-z[:,:2]/z[:,2:] for z in rel]
 scale=cam.lens*1920/36
 off=np.array([cam.shift_x,cam.shift_y])*1920/scale
 info={'file':'R9-Fleet-'+name+'.png','frame':820,'lens':cam.lens,'shift':[cam.shift_x,cam.shift_y],'position':list(ob.location),'rotation':list(ob.rotation_quaternion),'fleet':[]}
 dirs=np.stack([np.cos(np.arange(48)*np.pi/48),np.sin(np.arange(48)*np.pi/48)])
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
cam=b.data.cameras.new('R9 Scale');scaleCam=b.data.objects.new('R9 Scale',cam);s.collection.objects.link(scaleCam)
cam.type='ORTHO';cam.ortho_scale=4410*S;cam.clip_start=1000;cam.clip_end=2.2e8
scaleCam.location=centre+Vector((0,455,5500))*S
s.camera=basecam
for scr in b.data.screens:
 for a in scr.areas:
  if a.type=='VIEW_3D':
   view=a.spaces.active;view.use_local_camera=True;view.camera=shots[0][0];view.region_3d.view_perspective='CAMERA';view.overlay.show_overlays=False
s['审核机位']='R9 Stern / R9 Bow / R9 Angle / R9 Scale'
assert not Path('Keel-R9.blend').exists()
b.ops.wm.save_as_mainfile(filepath=str(Path('Keel-R9.blend').resolve()),copy=True,compress=True)
configure()
for ob,info in shots:
 s.camera=ob
 s.render.filepath=str(Path(info['file']).resolve())
 if not Path(info['file']).exists():'model-only' not in __import__('sys').argv and b.ops.render.render(write_still=True)
 print('DONE',info['file'],flush=True)


s.camera=scaleCam
for k,o in zip(roster,ships):
 if k not in ['01','24','26']:
  for a in [o]+list(o.children_recursive):a.hide_render=True
s.render.filepath=str(Path('R9-Scale.png').resolve())
'model-only' not in __import__('sys').argv and b.ops.render.render(write_still=True)
