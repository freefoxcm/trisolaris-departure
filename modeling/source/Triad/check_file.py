from pathlib import Path
import json,bpy as b,numpy as np
D=Path(__file__).parent;s=b.context.scene
data=json.loads((D/'catalog.json').read_text(encoding='utf8'))
assert s.render.engine=='CYCLES' and s.view_settings.view_transform=='AgX'
assert s.unit_settings.system=='METRIC' and s.unit_settings.scale_length==1.
assert not b.utils.blend_paths()
assert len([o for o in s.objects if o.type=='CAMERA'])==18
assert len(data)==6
for key,inf in data.items():
 root=next(o for o in s.objects if o.type=='EMPTY' and o.get('舰号')==key)
 assert len(root.children)==inf['parts']
 assert sum(len(o.data.polygons) for o in root.children)==inf['faces']
 assert all(o.type=='MESH' for o in root.children)
 stats=[0,0,0]
 for ob in root.children:
  m=ob.data
  idx=np.empty(len(m.loops),np.int32)
  m.loops.foreach_get('edge_index',idx)
  vn=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',vn)
  assert np.isfinite(vn).all()
  stats[0]+=len(vn)//3
  n=np.bincount(idx,minlength=len(m.edges))
  stats[1]+=int((n==1).sum());stats[2]+=int((n>2).sum())
 inf.update(vertices=stats[0],boundary=stats[1],multi=stats[2])
 print(key,stats)
 assert stats[1]==stats[2]==0
 for name in ['检查','反向','腹侧']:
  assert s.objects[key+' · '+name].data.dof.use_dof
(D/'geometry.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
print('Triad verified')
