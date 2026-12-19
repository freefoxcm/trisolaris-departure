import bpy as b,json,hashlib,itertools
from pathlib import Path
from mathutils import Vector
s=b.context.scene;O=s.objects;sc=O['Mothership'].parent
r=json.loads(Path('R8-roster.json').read_text(encoding='utf8'))['active']
ships={k:O[q['object']] for k,q in r.items()}
assert len(ships)==27 and len([o for o in sc.children if o.type=='MESH'])==27
assert not b.data.libraries and not b.utils.blend_paths()
assert s.camera.name=='Dolly' and s.render.engine=='CYCLES' and s.view_settings.view_transform=='AgX'
assert (s.render.resolution_x,s.render.resolution_y,s.render.fps,s.frame_start,s.frame_end)==(1920,1080,60,1,1800)
assert all(O['R8 '+name].type=='CAMERA' for name in ('Stern','Angle','Bow'))
assert len([o for o in ships['01'].children if o.name.startswith(('L01','L02','L03')) and any(c.type=='LIMIT_LOCATION' for c in o.constraints)])==3
assert len([o for o in ships['25'].children if o.type=='FONT' and o.data.body=='25'])==2
assert len([o for o in ships['25'].children if o.name.startswith('光路')])==4
for k in ('24','25','26','27'):
 o=ships[k]
 assert len([t for t in o.children if t.type=='FONT' and t.data.body==k])>=2
 assert all(t.parent==o for t in o.children_recursive)
 assert tuple(o.scale)==((3.,3.,3.) if k in ('24','26') else (1.,1.,1.))
assert len([o for o in ships['27'].children if o.type=='MESH' and o.data.attributes.get('Uplink') and '光路' in o.name])==4
assert all(ships[q['opposite']]['舰种']==ships[k]['舰种'] for k,q in r.items() if k!='01')
import numpy as np
points=np.load('R7-points.npz')
boxes=[]
for k,o in ships.items():
 p=points[{'26':'24','27':'25'}.get(k,k)]*o.scale.x+np.array(o.location)
 boxes.append((p.min(0),p.max(0)))
gap=min(float(np.maximum(a-d,c-h).max()) for (a,h),(c,d) in itertools.combinations(boxes,2))
print('minimum gap',gap,flush=True)
lo,hi=map(np.array,zip(*boxes));closest=1e9
metrics={}
for k,o in ships.items():
 assert o['舰号']==k and o.parent==sc
 assert (o.location*5-Vector(r[k]['offsetKm'])).length<.01
 allmesh=[a for a in [o]+list(o.children_recursive) if a.type=='MESH']
 metrics[k]=dict(name=o.name,role=o['舰种'],mesh=len(allmesh),faces=sum(len(a.data.polygons) for a in allmesh))
 if k!='01':
  p=ships[r[k]['opposite']]
  assert (o.location-Vector((-p.location.x,p.location.y,p.location.z))).length<.001
print('Checks',metrics['01'],metrics['24'],metrics['25'],flush=True)
maxerr=0;frames=[]
for f in range(1,1801):
 s.frame_set(f)
 root=sc.matrix_world.translation
 eye=np.array((s.camera.matrix_world.translation-root)/5000)
 closest=min(closest,float(np.linalg.norm(np.maximum(np.maximum(lo-eye,eye-hi),0),axis=1).min()))
 for k,o in ships.items():
  maxerr=max(maxerr,(o.matrix_world.translation-root-o.location*5000).length)
 if f in (1,90,170,301,465,650,820,1080,1400,1800):
  for name in ('Dolly','Bow inspection','Crown inspection'):
   c=s.objects[name];frames.append((name,f,[round(x,4) for row in c.matrix_world for x in row],c.data.lens,round(c.data.dof.focus_distance,3)))
assert maxerr<4
h=hashlib.sha256(json.dumps(frames).encode()).hexdigest()
print('closest',closest)
assert closest>0
print('Dolly',h,'max deviation',maxerr,flush=True)
Path('R8-verified.json').write_text(json.dumps(dict(ships=metrics,frames=1800,trajectory=h,maximumErrorMetres=maxerr,minBoxGapKm=gap*5,cameraClearanceKm=closest*5,external=[],reviewFrame=820),ensure_ascii=False,indent=2),encoding='utf8')
