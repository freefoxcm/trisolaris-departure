import bpy as b,json,hashlib,itertools
from pathlib import Path
from mathutils import Vector
s=b.context.scene;O=s.objects;sc=O['Mothership'].parent
r=json.loads(Path('R7-roster.json').read_text(encoding='utf8'))['active']
ships={k:O[q['object']] for k,q in r.items()}
assert len(ships)==25 and len([o for o in sc.children if o.type=='MESH'])==25
assert not b.data.libraries and not b.utils.blend_paths()
assert s.camera.name=='Dolly' and s.render.engine=='CYCLES' and s.view_settings.view_transform=='AgX'
assert (s.render.resolution_x,s.render.resolution_y,s.render.fps,s.frame_start,s.frame_end)==(1920,1080,60,1,1800)
assert all(O['R7 '+name].type=='CAMERA' for name in ('Stern','Angle','Bow'))
assert len([o for o in ships['01'].children if o.name.startswith(('L01','L02','L03')) and any(c.type=='LIMIT_LOCATION' for c in o.constraints)])==3
assert len([o for o in ships['25'].children if o.type=='FONT' and o.data.body=='25'])==2
assert len([o for o in ships['25'].children if o.name.startswith('光路')])==4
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
 for k,o in ships.items():
  maxerr=max(maxerr,(o.matrix_world.translation-root-o.location*5000).length)
 if f in (1,90,170,301,465,650,820,1080,1400,1800):
  for name in ('Dolly','Bow inspection','Crown inspection'):
   c=s.objects[name];frames.append((name,f,[round(x,4) for row in c.matrix_world for x in row],c.data.lens,round(c.data.dof.focus_distance,3)))
assert maxerr<4
h=hashlib.sha256(json.dumps(frames).encode()).hexdigest()
print('Dolly',h,'max deviation',maxerr,flush=True)
Path('R7-verified.json').write_text(json.dumps(dict(ships=metrics,frames=1800,trajectory=h,maximumErrorMetres=maxerr,external=[],reviewFrame=820),ensure_ascii=False,indent=2),encoding='utf8')
