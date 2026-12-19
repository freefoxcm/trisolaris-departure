import bpy as b,sys,numpy as np,json,os
from pathlib import Path
from mathutils import Vector as V
D=Path(__file__).resolve().parent
s=b.context.scene;o=s.objects['Mothership']
assert s.render.engine=='CYCLES' and s.view_settings.view_transform=='AgX'
assert not b.data.libraries and not any(a.source=='FILE' and not a.packed_file for a in b.data.images)
assert not any(a.name.startswith(('Array.','Radar.','Escort','Scout','Strike','Supply','Watch')) for a in s.objects)
objects=[o]+[x for x in s.objects if x.type=='MESH' and x.parent==o]
report={'version':b.app.version_string,'scene':s.name,'render':s.render.engine,'view':s.view_settings.view_transform,'look':s.view_settings.look,'frameRate':s.render.fps,'frames':s.frame_end,'motionBlur':s.render.motion_blur_shutter,'sampling':s.cycles.samples,'width':s.render.resolution_x,'height':s.render.resolution_y,'lights':len([a for a in s.objects if a.type=='LIGHT']),'materials':len(b.data.materials),'objects':{},'cuts':{},'externalLibraries':len(b.data.libraries)}
lo=[];hi=[]
for obj in objects:
 me=obj.data
 pos=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',pos);pos=pos.reshape(-1,3)
 assert np.isfinite(pos).all()
 lo.append(pos.min(0));hi.append(pos.max(0))
 import bmesh
 bm=bmesh.new();bm.from_mesh(me)
 row=dict(verts=len(bm.verts),faces=len(bm.faces),boundary=sum(e.is_boundary for e in bm.edges),loose=sum(e.is_wire for e in bm.edges),degenerate=sum(f.calc_area()<1e-9 for f in bm.faces),inconsistent=sum(e.is_manifold and not e.is_contiguous for e in bm.edges))
 row['nonManifoldEdges']=sum(not e.is_manifold for e in bm.edges)
 row['nonManifoldVertices']=sum(not v.is_manifold for v in bm.verts)
 report['objects'][obj.name]=row;bm.free()
report['dimensions_m']=(np.max(hi,axis=0)-np.min(lo,axis=0)).tolist()
report['baseFaces']=sum(r['faces'] for r in report['objects'].values())
cur=None;v0=None
for f in range(1,s.frame_end+1):
 s.frame_set(f);c=s.camera
 assert c.data.dof.use_dof and c.data.dof.focus_distance>0 and c.data.clip_start>0
 assert np.isfinite(np.array(c.matrix_world)).all()
 if c.name!=cur:
  cur=c.name;v0=None;d=report['cuts'][cur]=dict(start=f,lens=c.data.lens,moves=[],turns=[])
 if v0 is not None:
  d['moves'].append((c.location-v0).length);d['turns'].append(float(c.rotation_quaternion.rotation_difference(q0).angle))
 v0=c.location.copy();q0=c.rotation_quaternion.copy();d['end']=f
for d in report['cuts'].values():
 for name in ('moves','turns'):
  a=d.pop(name);d[name+'Range']=[min(a),max(a)]
assert len(report['cuts'])==3
(D/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print(report['baseFaces'],report['cuts'],report['dimensions_m'],flush=True)
