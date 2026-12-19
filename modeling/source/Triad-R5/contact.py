from mathutils.bvhtree import BVHTree
from mathutils import Vector
import numpy as np
from collections import defaultdict
def check(serial,objs,correct=False):
 xyz=[];faces=[];regions=[];links=[];sizes=0;groups=[]
 for ob in objs:
  m=ob.data
  v=np.empty((len(m.vertices),3),np.float32);m.vertices.foreach_get('co',v.ravel())
  xyz.append(v)
  polys=[tuple(k+sizes for k in f.vertices) for f in m.polygons]
  faces.extend(polys)
  links.extend([(ed.vertices[0]+sizes,ed.vertices[1]+sizes) for ed in m.edges])
  groups.extend([ob.name]*len(v))
  sizes+=len(v)
 a=np.concatenate(xyz);par=list(range(len(a)))
 def head(a):
  while par[a]!=a:
   par[a]=par[par[a]];a=par[a]
  return a
 def merge(i,j):
  i=head(i);j=head(j)
  if i!=j:par[max(i,j)]=min(i,j)
 for i,j in links:merge(i,j)
 ids=[head(f[0]) for f in faces]
 mesh=BVHTree.FromPolygons(a.tolist(),faces,epsilon=.003)
 for i,j in mesh.overlap(mesh):
  if ids[i]!=ids[j]:merge(ids[i],ids[j])
 root=head(0)
 islands=defaultdict(list);main=[]
 for i in range(len(a)):
  k=head(i)
  if k!=root:islands[k].append(i)
  else:main.append(i)
 bb=BVHTree.FromPolygons(a.tolist(),[f for i,f in enumerate(faces) if head(ids[i])==root])
 repairs=[];log=[]
 for k,idx in islands.items():
  v=a[idx];p=v.mean(0);r=(v.max(0)-v.min(0));q,n,f,gap=bb.find_nearest(Vector(p))
  if (q-Vector(p)).dot(n)>0:continue
  candidates=[]
  for pt in v[::max(1,len(idx)//24)]:
   near,n,face,dist=bb.find_nearest(Vector(pt))
   candidates.append((dist,pt,near,n))
  dist= min(x[0] for x in candidates)
  _,pt,near,n=next(x for x in candidates if x[0]==dist)
  if dist>.005:
   log.append((round(dist,3),groups[k],p.round(2).tolist(),len(idx)))
   repairs.append((Vector(pt).lerp(Vector(p),.091),near-n*.051,n,float(min(max(r.max()*.106,.029),.31))))
 print('Contact',serial,len(a),len(main),len(islands),len(log),max((l[0] for l in log),default=0),flush=True)
 return repairs
