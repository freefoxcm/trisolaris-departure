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
 assert root['舰首方向']=='+Y'
 if key in ('15','16'):
  units=[o for o in root.children if '武器单元' in o.name]
  engines=[o for o in root.children if '主推进器' in o.name]
  assert len(units)==2 and len(engines)==1
  boxes=[np.array(o.bound_box) for o in [*units,*engines]]
  print(key,[(v.min(0).tolist(),v.max(0).tolist()) for v in boxes],flush=True)
  assert min(v[:,1].min() for v in boxes[:2])>60
  # The grouped engine mesh includes its outboard service windows forward of the shroud.
  assert boxes[-1][:,1].max()<0 and boxes[-1][:,1].min()<-106
  e=engines[0].data
  emit={i for i,m in enumerate(e.materials) if m.name.split()[-1] in ('low','blue','cold','hot')}
  wells=np.array([list(p.center) for p in e.polygons if p.material_index in emit])
  assert len(wells)>0 and wells[:,1].max()<-104
  assert sorted(set(int(round(x/11.62)) for x in wells[:,0]))==[-1,0,1]
  inf['engine_emission_y']=[float(wells[:,1].min()),float(wells[:,1].max())]
  assert boxes[0][:,0].mean()*boxes[1][:,0].mean()<0
  inf['layout']={o.name:np.array([v.min(0),v.max(0)]).round(3).tolist() for o,v in zip([*units,*engines],boxes)}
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
