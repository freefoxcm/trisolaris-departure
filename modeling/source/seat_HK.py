import bpy as b
from mathutils.bvhtree import BVHTree
from mathutils import Vector
for n in ('Watch','Watch.001'):
 o=b.data.objects[n];m=o.data
 t=BVHTree.FromPolygons([v.co for v in m.vertices],[p.vertices[:] for p in m.polygons])
 for kind in (0,1,2):
  print(n,kind)
  for y in ((-24,-20,-16,-11,-7,-2,4,8) if kind<2 else (-15,-12,-8,-5,0,3,6)):
   hits=[]
   for x in ((0,3,5,7,9,11,13) if kind<2 else (-11,-9,-6,-4,-2,0,2,4,6)):
    pt=((x,y,100),(x,y,-100),(100,y,x))[kind];dir=((0,0,-1),(0,0,1),(-1,0,0))[kind]
    h=t.ray_cast(Vector(pt),Vector(dir))
    hits.append(round(100-h[3],2))
   print(y,hits)
