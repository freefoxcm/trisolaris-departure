from pathlib import Path
import bpy as b,numpy as np, json,itertools
from mathutils import Vector as V,Matrix
s=b.context.scene;s.frame_set(820);O=b.data.objects
roster=json.loads(Path('R9-roster.json').read_text(encoding='utf8'))['active']
mount=O['Mothership'].parent
S=5000
sources=["Triad-R6/Keel-R6","Mother01/Mothership-01-FlatDeck","Vigil09/Pass18/Vigil-24-Pass18","Relay08/Pulse/Keel-R4-Pulse"]
def append(idx,root,tag,group):
 src=json.loads(Path('R10-'+Path(sources[idx]).name+'.json').read_text(encoding='utf8'))
 rows=[o for o in src['objects'] if o[0]==root or o[2]==root and o[1]!='CAMERA']
 assert not any(q[6] for q in rows if q[0]!=root)
 with b.data.libraries.load(str(Path(sources[idx]+'.blend').resolve()),link=False) as (fr,to):
  to.objects=[q[0] for q in rows]
 top=b.data.collections.new(group);s.collection.children.link(top)
 local={}
 for o,q in zip(to.objects,rows):
  assert o and (o.type!='MESH' or len(o.data.polygons)==q[10])
  gn=q[9][0]
  if gn not in local:
   g=b.data.collections.new(gn.replace('08  ∙','25  ∙'));top.children.link(g);local[gn]=g
  local[gn].objects.link(o)
  if q[0]==root:r=o
  if o.type=='FONT' and tag=='25' and o.data.body.strip().startswith('08'):
   o.data.body=o.data.body.replace('08','25');o.name=o.name.replace('08','25')
  if o.type=='LIGHT' and idx!=3 and o.data.type!='SUN':
   d=o.data;d.energy*=S*S
   if d.type=='AREA':
    d.size*=S
    if d.shape in ['RECTANGLE','ELLIPSE']:d.size_y*=S
   else:d.shadow_soft_size*=S
   if d.use_custom_distance:d.cutoff_distance*=S
 if idx==2:
  hub=r;r=next(o for o in to.objects if o.name.startswith('01   /   深龙骨'))
  for k in hub.keys():r[k]=hub[k]
  for o in to.objects:
   if o not in (r,hub):o.parent=r
  hub.parent=None
 if idx!=3:
  mats={m for o in to.objects if o and o.type=='MESH' for m in o.data.materials if m and m.node_tree}
  for m in mats:
   for n in list(m.node_tree.nodes):
    if n.type in ['PRINCIPLED_VOLUME','VOLUME_SCATTER','VOLUME_ABSORPTION']:
     for inp in ('Density','Emission Strength'):
      if inp not in n.inputs:continue
      dest=n.inputs[inp]
      if not dest.is_linked:dest.default_value/=S
      else:
       tree=m.node_tree;a=tree.nodes.new('ShaderNodeMath');a.operation='MULTIPLY';a.inputs[1].default_value=1/S;a.location=n.location-V((200,90));tree.links.new(dest.links[0].from_socket,a.inputs[0]);tree.links.new(a.outputs[0],dest)
 if idx==2:O.remove(hub,do_unlink=True)
 r.parent=mount;r.matrix_parent_inverse=Matrix.Identity(4);r['舰号']=tag
 return r
old=O['Mothership'];old.name='R9 hull'
top=b.data.collections.get("01 · 弧光 · 舰体与机库")
cargo=list(old.children_recursive)
assert len(cargo)>200 and not any(o.type=='CAMERA' for o in cargo)
assert top and set(top.all_objects)==set(cargo+[old])
for ob in cargo:O.remove(ob,do_unlink=True)
for g in list(top.children):b.data.collections.remove(g)
b.data.collections.remove(top)
centre=old.matrix_world.translation.copy()
m=append(1,'Mothership','01','01 · 弧光 · 平头双叉甲板')
for o in s.objects:
 for c in o.constraints:
  if hasattr(c,'target') and c.target==old:c.target=m
 if o.type=='CAMERA' and o.data.dof.focus_object==old:o.data.dof.focus_object=m
O.remove(old,do_unlink=True);m.name='Mothership';m.location=(0,0,0)
import hashlib
from mathutils import Vector
roster['01']['design']='弧光 · 平头双叉'
roster['01']['source']='Mother01/Mothership-01-FlatDeck.blend'
src=json.loads(Path('R10-Mothership-01-FlatDeck.json').read_text(encoding='utf8'))
for k in ('01',):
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

m=O['Mothership']
newpts=[];hashes={}
for o in [m]+list(m.children_recursive):
 if o.type!='MESH':continue
 q=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',q)
 hashes[o.name]=hashlib.sha256(q.tobytes()).hexdigest()
 p=q.reshape(-1,3)@np.array(o.matrix_world.to_3x3()).T/S+np.array(o.matrix_world.translation-centre)/S
 newpts.append(p)
assert hashes==src['meshHashes'],set(hashes.keys())^set(src['meshHashes'])
p=np.concatenate(newpts)
assert np.allclose(np.ptp(p,axis=0),src['size'],atol=.01)
np.save("R10-mother.npy",p)
factor=src['size'][1]*5/json.loads(Path('R9-verified.json').read_text(encoding='utf8'))['motherKm'][1]
scale10=2.1*factor
print('IMPORT',len(hashes),src['size'],factor,scale10,flush=True)
ships=[O[r['object']] for r in roster.values()]
seen=set();lights=set()
for k in ('24','26'):
 o=O[roster[k]['object']]
 assert all(abs(x-2.1)<1e-6 for x in o.scale)
 o.scale=(scale10,)*3;o['相对原型倍率']=scale10
 roster[k]['scaleFromR7']=scale10
 for a in [o]+list(o.children_recursive):
  if a.type=='LIGHT' and a.data not in lights:
   d=a.data;lights.add(d);d.energy*=factor**2
   if d.type=='AREA':
    d.size*=factor
    if d.shape in ['RECTANGLE','ELLIPSE']:d.size_y*=factor
   elif d.type!='SUN':d.shadow_soft_size*=factor
   if d.use_custom_distance:d.cutoff_distance*=factor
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
      mul.inputs[1].default_value/=factor
     else:inp.default_value/=factor
s['修订']='R10 · 平头双叉甲板与下垂舰艏';s['修订说明']='两艘望舒舰长约为母舰的 93.3%，不计推进尾焰。原编队舰位保持不变。'
s.frame_set(820);b.context.view_layer.update()
Path('R10-roster.json').write_text(json.dumps(dict(count=27,active=roster,vacant={}),ensure_ascii=False,indent=2),encoding='utf8')
cache=np.load('R7-points.npz')
shippts=[cache[{'26':'24','27':'25'}.get(k,k)]*o.scale.x+np.array(o.location) for k,o in zip(roster,ships)]
shippts[0]=p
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
Path('positions-R10.json').write_text(json.dumps(positions))
for name in ['Stern','Angle','Bow']:
 ob=O['R9 '+name];cam=ob.data;ob.name=cam.name='R10 '+name
 rel=[(q-np.array((ob.location-centre)/S))@np.array(ob.rotation_quaternion.to_matrix()) for q in shippts]
 assert max(z[:,2].max() for z in rel)<0
 points=[-z[:,:2]/z[:,2:] for z in rel]
 scale=cam.lens*1920/36
 off=np.array([cam.shift_x,cam.shift_y])*1920/scale
 info={'file':'R10-Fleet-'+name+'.png','frame':820,'lens':cam.lens,'shift':[cam.shift_x,cam.shift_y],'position':list(ob.location),'rotation':list(ob.rotation_quaternion),'fleet':[]}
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
scaleCam=O['R9 Scale'];scaleCam.name=scaleCam.data.name='R10 Scale'
s.camera=basecam
for scr in b.data.screens:
 for a in scr.areas:
  if a.type=='VIEW_3D':
   view=a.spaces.active;view.use_local_camera=True;view.camera=shots[0][0];view.region_3d.view_perspective='CAMERA';view.overlay.show_overlays=False
s['审核机位']='R10 Stern / R10 Bow / R10 Angle / R10 Scale'
assert not Path('Keel-R10.blend').exists()
b.ops.wm.save_as_mainfile(filepath=str(Path('Keel-R10.blend').resolve()),copy=True,compress=True)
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
s.render.filepath=str(Path('R10-Scale.png').resolve())
'model-only' not in __import__('sys').argv and b.ops.render.render(write_still=True)
