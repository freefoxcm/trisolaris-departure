from pathlib import Path
import bpy as b, json, hashlib,numpy as np
from mathutils import Vector
def info(name):return json.loads(Path(name).read_text(encoding='utf8'))
roster=info('R3-roster.json')
active=roster['active']
old=info('positions-R2.json')
def digest(o):
 m=o.data
 h=hashlib.sha256()
 for data,key,size,dtype in [(m.vertices,'co',3,np.float32),(m.loops,'vertex_index',1,np.int32),(m.polygons,'material_index',1,np.int32)]:
  buf=np.empty(len(data)*size,dtype)
  data.foreach_get(key,buf)
  h.update(buf.tobytes())
 return h.hexdigest()
def audit(orig):
 s=b.context.scene
 assert s.camera.name=='Dolly' and not b.utils.blend_paths()
 assert s.render.use_motion_blur and s.camera.data.dof.use_dof
 assert (s.frame_start,s.frame_end,s.render.fps,s.render.resolution_x,s.render.resolution_y)==(1,1800,60,1920,1080)
 objs=s.objects
 parent=objs['Mothership'].parent
 bases=[o for o in objs if o.type=='MESH' and o.parent==parent]
 assert len(bases)==(21 if orig else 17)
 ships={k:objs[old[int(k)-1][0] if orig else row['object']] for k,row in active.items()}
 if not orig:
  assert not any(o.name.startswith('Strike') for o in objs)
  assert len([o for o in bases if o['舰种']=='侦察舰'])==2
  for k,o in ships.items():
   assert o['舰种']==active[k]['role'] and o['舰号']==k
   assert [round(q*5) for q in o.location]==active[k]['offsetKm']
 for label in ['Stern','Angle','Bow']:
  cam=objs[('R2 ' if orig else 'R3 ')+label]
  source=info('R2-Fleet-'+label+'.json')
  assert abs(cam.data.lens-source['lens'])<1.e-5 and list(cam.location)==source['position']
 checks={k:(digest(o),[m.name if m else '' for m in o.data.materials],sorted(c.name for c in o.children)) for k,o in ships.items()}
 trace=hashlib.sha256()
 for f in range(1,1801):
  s.frame_set(f)
  v={k:ob.matrix_world.translation for k,ob in ships.items()}
  if not orig:
   for k,o in ships.items():
    if k=='01':continue
    p=v[k]-v['01'];q=v[o['对舰编号']]-v['01']
    assert max(abs(p.x+q.x),abs(p.y-q.y),abs(p.z-q.z))<4
  for o in [s.camera,*ships.values()]:trace.update(np.asarray(o.matrix_world,np.float32).tobytes())
  trace.update(np.asarray([s.camera.data.lens,s.camera.data.dof.focus_distance],np.float32).tobytes())
 s.frame_set(820)
 return checks,trace.hexdigest(),len(objs)
new,h3,n3=audit(False)
b.ops.wm.open_mainfile(filepath=str(Path('Keel-R2.blend').resolve()))
ref,h2,n2=audit(True)
assert new==ref and h3==h2 and n2-n3==20
def single():
 s=b.context.scene
 return sorted(digest(o) for o in s.objects if o.type=='MESH')
b.ops.wm.open_mainfile(filepath=str(Path('Strike-07-LH.blend').resolve()))
base=single()
b.ops.wm.open_mainfile(filepath=str(Path('Scout-07-R3.blend').resolve()))
assert base==single() and len(base)==9 and b.context.scene['舰种']=='侦察舰'
report={'ships':17,'pairs':8,'frames':1800,'removed_hulls':4,'removed_lights':16,'matchesR2':True,'cameraAndFormation':h3,'meshHashes':{k:v[0] for k,v in new.items()},'standaloneMeshes':len(base)}
Path('R3-verified.json').write_text(json.dumps(report,indent=2))
print('R3 VERIFIED',h3,flush=True)
