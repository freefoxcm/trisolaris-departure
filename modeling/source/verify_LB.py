from pathlib import Path
import sys
exec(Path('yard_LB.py').read_text(encoding='utf8').split('# Static sci-fi')[0])
from mathutils.bvhtree import BVHTree
import hashlib,numpy as np
def digest(o,field,key,dtype,n=1,lim=None):
 arr=np.empty(len(getattr(o,field))*n,dtype=dtype)
 getattr(o,field).foreach_get(key,arr)
 return hashlib.sha256(arr.reshape(-1,n)[:lim].tobytes()).hexdigest()
def signature(ob,limit):
 m=ob.data
 vn,fn,ln=limit or [len(m.vertices),len(m.polygons),len(m.loops)]
 return [vn,fn,ln,digest(m,'vertices','co',np.float32,3,vn),digest(m,'polygons','material_index',np.int32,1,fn),digest(m,'loops','vertex_index',np.int32,1,ln)]
def check(i):
 p=Yard(i)
 bm=p.bm
 parts=[]
 hull=[]
 seen=set()
 centers=[]
 inv=p.ax.inverted()
 for v in bm.verts:
  if not any(z>=2 for z in v[p.layer].keys()):
   hull.append(v)
   continue
  if v in seen:continue
  todo=[v];vv=[]
  while todo:
   u=todo.pop()
   if u in seen:continue
   seen.add(u);vv.append(u)
   todo.extend(e.other_vert(u) for e in u.link_edges)
  assert all(e.is_manifold and e.is_contiguous for u in vv for e in u.link_edges)
  assert all(f.calc_area()>1e-7 for u in vv for f in u.link_faces)
  center=inv@(sum((u.co for u in vv),Vector())/len(vv))
  centers.append([round(x,3) for x in center])
  parts.append(vv)
 def tree(vv):
  lookup={v:j for j,v in enumerate(vv)}
  return BVHTree.FromPolygons([v.co for v in vv],[[lookup[v] for v in f.verts] for f in {f for v in vv for f in v.link_faces}],epsilon=.00001)
 trees=list(map(tree,parts))
 queue=[tree(hull)]
 pending=set(range(len(parts)))
 while queue and pending:
  a=queue.pop()
  touch={j for j in pending if a.overlap(trees[j])}
  pending-=touch
  queue.extend(trees[j] for j in touch)
 result=dict(addedVertices=len(seen),parts=len(parts),detached=[centers[j] for j in pending],groups=[g.name for g in p.o.vertex_groups][2:])
 local={v:inv@v.co for v in bm.verts}
 stern=min(t.y for t in local.values())
 bow=max(t.y for t in local.values())
 end=max(local[v].y for v in seen)
 result['sternToBow']=[round(stern,3),round(bow,3)]
 result['furthestNewVertexFromStern']=round((end-stern)/(bow-stern),4)
 # Include the swept wing tips when measuring length. Check actual seats separately from barrel ends.
 assert end<0
 result['mountFrontsFromStern']=[round((max(local[v].y for v in seen if k in v[p.layer])-stern)/(bow-stern),4) for k in (2,6,7)]
 assert max(result['mountFrontsFromStern'])<.5
 result['mountCentersFromStern']=[round((h-stern)/(bow-stern),4) for h in (-36.8,-42.15)]
 print(i+1,result,flush=True)
 bm.free()
 return result
if sys.argv[-1]=='check':
 exec(Path('yard_LB.py').read_text(encoding='utf8').split('# Static sci-fi')[1].split('\n',1)[1].split('def preview(')[0])
for_write=sys.argv[-1]=='orig'
base=Path('LA-base.json')
orig={} if for_write else json.loads(base.read_text(encoding='utf8'))
scene=dict(camera=s.camera.name,frame=s.frame_current,res=[s.render.resolution_x,s.render.resolution_y],range=[s.frame_start,s.frame_end,s.render.fps],positions=[list(v.location) for v in vessels])
if for_write:orig['scene']=scene
else:assert scene==orig['scene']
report={}
for i,ob in enumerate(vessels):
 if for_write:orig[ob.name]=signature(ob,None)
 else:
  old=orig[ob.name]
  new=i in (5,6,7,14,15,16)
  assert signature(ob,old[:3] if new else None)==old,ob.name
  if new:report[str(i+1)]=check(i)
if for_write:base.write_text(json.dumps(orig,indent=1),encoding='utf8')
else:
 Path('LB-check.json').write_text(json.dumps(dict(scene=scene,originalMeshChecks=21,added=report),indent=1,ensure_ascii=False),encoding='utf8')
 assert not any(r['detached'] for r in report.values())
