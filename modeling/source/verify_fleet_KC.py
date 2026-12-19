import bpy as b, hashlib, json, numpy as np
from pathlib import Path
from mathutils import Vector
s=b.context.scene;O=b.data.objects
def value_hash(x):
 return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
def mesh_key(me):
 h=hashlib.sha256()
 for seq,name,dtype,n in [(me.vertices,'co',np.float32,3),(me.loops,'vertex_index',np.int32,1),(me.polygons,'loop_start',np.int32,1),(me.polygons,'material_index',np.int32,1),(me.polygons,'use_smooth',np.bool_,1)]:
  a=np.empty(len(seq)*n,dtype);seq.foreach_get(name,a);h.update(a.tobytes())
 return h.hexdigest()
def report():
 s=b.context.scene;O=b.data.objects
 assert (s.camera.name,s.frame_start,s.frame_end,s.render.fps,s.render.resolution_x,s.render.resolution_y,s.render.engine)==('Dolly',1,1800,60,1920,1080,'CYCLES')
 assert s.camera.data.dof.use_dof and s.render.use_motion_blur
 assert not b.utils.blend_paths()
 parent=O['Mothership'].parent
 fleet=[o for o in s.objects if o.type=='MESH' and o.parent==parent]
 assert len(fleet)==21
 s.frame_set(820)
 transforms={o.name:[list(r) for r in o.matrix_world] for o in fleet}
 blocks={o.name:mesh_key(o.data) for o in s.objects if o.type=='MESH' and o.parent}
 angles={o.name:round(o.rotation_euler.x,6) for o in s.objects if o.name.startswith(('Radar.','Array.'))}
 limits={}
 for o in fleet:
  box=[(x.matrix_world@Vector(p)-parent.matrix_world.translation)/5000 for x in [o]+[y for y in o.children if y.type=='MESH'] for p in x.bound_box]
  limits[o.name]=[[min(p[j] for p in box),max(p[j] for p in box)] for j in range(3)]
 for n in ['Watch','Watch.001']:
  for o in fleet:
   if o.name!=n:assert any(hi<a or lo>c for (lo,hi),(a,c) in zip(limits[n],limits[o.name])),(n,o.name)
 track=[]
 for k in range(1,1801):
  s.frame_set(k);track.append([[list(x) for x in ob.matrix_world] for ob in (s.camera,parent)])
 return dict(meshes=blocks,pose=value_hash(transforms),track=value_hash(track),tilt=angles)
base=report()
b.ops.wm.open_mainfile(filepath=str(Path("Keel-JF.blend").resolve()))
prev=report()
assert prev['pose']==base['pose'] and prev['track']==base['track']
changes=sorted(n for n in base['meshes'] if prev['meshes'][n]!=base['meshes'][n])
assert changes==['Watch','Watch.001'],changes
assert len(base['tilt'])==4 and all(x==0 for x in base['tilt'].values())
print("PASS",changes,base['tilt'])
Path("manifest-JF-KC.json").write_text(json.dumps(dict(JF=prev,KC=base,changed_meshes=changes),indent=2))
