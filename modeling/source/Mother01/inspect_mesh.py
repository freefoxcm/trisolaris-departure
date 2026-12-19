import bpy as b,bmesh,numpy as np,collections
o=b.data.objects['Mothership'];m=o.data;bm=bmesh.new();bm.from_mesh(m)
print('start')
print(collections.Counter(e.link_faces[0].material_index for e in bm.edges if e.is_boundary))
for d in [.0001]:
 print('weld',len(bmesh.ops.find_doubles(bm,verts=list(bm.verts),dist=d)['targetmap']))
 bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=d)
 print('after',collections.Counter(len(e.link_faces) for e in bm.edges))
print('end')
from mathutils.bvhtree import BVHTree
tree=BVHTree.FromObject(o,b.context.evaluated_depsgraph_get())
for y in range(-5,141,10):
 for x in [1,8,21]:
  z=150;pts=[]
  for j in range(7):
   a,n,i,d=tree.ray_cast((x,y,z),(0,0,-1))
   if not a or a.z<19:break
   z=a.z-.025;pts.append((round(a.z,1),m.polygons[i].material_index))
  print(y,x,pts)
