import bpy as b,numpy as np
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
D=Path(__file__).parent
s=b.context.scene;o=s.objects['Mothership'];m=o.data
def parts(me):
 p=np.empty(3*len(me.vertices),'f');me.vertices.foreach_get('co',p);p=p.reshape(-1,3)
 E=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',E);E=E.reshape(-1,2)
 label=np.arange(len(p))
 for j in range(60):
  A=label[E[:,0]];B=label[E[:,1]]
  if np.array_equal(A,B):break
  np.minimum.at(label,np.maximum(A,B),np.minimum(A,B))
  label=label[label]
 assert j<59
 key,idx,cnt=np.unique(label,return_inverse=True,return_counts=True)
 low=np.full((len(key),3),np.inf);high=-low
 np.minimum.at(low,idx,p);np.maximum.at(high,idx,p)
 return p,idx,low,high,cnt
p,idx,lo,hi,cnt=parts(m)
print('parts',len(cnt))
def touch(xa,xb,ya,yb,za,zb):
 return np.where(((lo<[xb,yb,zb])&(hi>[xa,ya,za])).all(1))[0]
for bounds in [(-52,52,385,505,22,76),(-110,110,349,551,24,50),(274,307,330,580,72.1,137),(235,276,550,596,72.1,137)]:
 print('bounds',bounds)
 reg=touch(*bounds);print(len(reg),cnt[reg].sum())
 for i in sorted(reg,key=lambda i:-np.prod(hi[i]-lo[i]))[:26]:
  print(i,cnt[i],lo[i].round(2),hi[i].round(2))
for i,g in enumerate(o.vertex_groups):print(i,g.name)
t=BVHTree.FromObject(o,b.context.evaluated_depsgraph_get())
for x,y in [(0,445),(45,400),(62,406),(92,413),(-108,450),(282,451.6),(256,572.4),(283,361),(283,391.2)]:
 z=160;hits=[]
 for j in range(26):
  a,n,i,d=t.ray_cast((x,y,z),(0,0,-1))
  if a is None or a.z<-6:break
  z=a.z-.013;hits.append((int(idx[m.polygons[i].vertices[0]]),round(a.z,2),m.polygons[i].material_index))
 print(x,y,hits)
for obj in o.children:
 if obj.type=='MESH':
  p,idx,lo,hi,cnt=parts(obj.data)
  reg=touch(-103,103,355,541,14,72.4)
  if len(reg)>0:print('extra',obj.name,len(reg),lo[reg].min(0),hi[reg].max(0))
 if obj.type=='LIGHT' and obj.location.z>68:print('light',obj.name,list(obj.location))
