from pathlib import Path
import numpy as np
exec(Path('yard_LG.py').read_text(encoding='utf8').split('# Static sci-fi')[0])
from mathutils.bvhtree import BVHTree
def coords(m):
 p=np.empty(len(m.vertices)*3,np.float32)
 m.vertices.foreach_get('co',p)
 return p.reshape(-1,3).astype(np.float64)
ships=[(i,vessels[i]) for i in (5,6,7,14,15,16)]
with b.data.libraries.load(str(Path('Keel-LE.blend').resolve()),link=False) as (src,dest):
 dest.meshes=[o.data.name for _,o in ships]
report={}
for (i,o),mesh in zip(ships,dest.meshes):
 a=np.array(axes(i).to_3x3())
 base=a/np.linalg.norm(a,axis=0)
 p=coords(o.data);old=coords(mesh)
 g=np.array([max([z.group for z in v.groups]+[-1]) for v in o.data.vertices])
 assert np.array_equal(p[g<6],old[g<6])
 unbank=p@base
 co=p@np.linalg.inv(a).T
 scale=np.linalg.norm(a,axis=0)
 r=[]
 for d,k in [(-1,6),(1,7)]:
  mask=(g==k)
  u=old[mask]@base;v=unbank[mask]
  U,_,V=np.linalg.svd((u-u.mean(0)).T@(v-v.mean(0)))
  R=U@V
  err=np.linalg.norm((u-u.mean(0))@R-(v-v.mean(0)),axis=1).max()
  assert err<.00003 and abs(R[1,0])<.000002 and abs(R[1,2])<.000002
  def plane(f):
   points=[]
   for t,ratio in [(-43,.982),(-26,.905)]:
    width=([34.9,34.55,43.4][(i-5)%9]-(1.72 if i>10 else 0))*ratio
    q=co[(g==1)&(np.abs(co[:,0]-width*d*f)<.0001)]
    q=q[np.argmax(q[:,2])]
    points.append(q)
   m,n=points
   return (m+(n-m)*((-42.15-m[1])/(n[1]-m[1])))*scale
  tangent=plane(.902)-plane(.64)
  slope=math.degrees(math.atan2(-tangent[2],abs(tangent[0])))
  roll=math.degrees(math.atan2(-d*R[0,2],R[0,0]))
  def tree(m):
   return BVHTree.FromPolygons(p.tolist(),[list(f.vertices) for f in o.data.polygons if m[f.vertices[0]]])
  overlaps=len(tree(mask).overlap(tree((g!=k)&(g!=k+2))))
  r.append(dict(roll=round(roll,4),side=round(slope,4),deviation=round(roll-slope,6),shapeError=round(err,7),overlaps=overlaps))
 print(i+1,r,flush=True)
 report[i+1]=r
Path('LG-alignment.json').write_text(json.dumps(report,indent=2))
assert all(abs(row['deviation'])<.001 and row['overlaps']==0 for sides in report.values() for row in sides)
