"""Measure line-of-sight separation without rendering images."""
import bpy as b
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=b.context.scene
s.frame_set(820)
root=b.data.objects['Mothership']
escort=b.data.objects['Supply']
trees={o:BVHTree.FromPolygons([v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons]) for o in (root,escort)}
print('Hull dimensions km', [round(q/1000,1) for q in root.dimensions])
print('Ratio',root.dimensions.y/root.dimensions.x)
c=s.camera
e=c.matrix_world.translation
def origin(o):return (e-o.matrix_world.translation)/5000
starts={o:origin(o) for o in trees}
def trace(o,d):return trees[o].ray_cast(starts[o],d)[0] is not None
def project(v):
 q=c.matrix_world.inverted()@v
 return (960-1760*q.x/q.z,540+1760*q.y/q.z)
def ray(x,y):return (c.matrix_world.to_quaternion()@Vector((x-960,540-y,-1760))).normalized()
# Find the nearest silhouette pixels at the port edge of the flight deck.
from mathutils.kdtree import KDTree
points=[]
for y in range(390,615):
 for x in range(330,611):
  if trace(root,ray(x,y)):
   points.append((x,y,0));break
tree=KDTree(len(points))
for n,p in enumerate(points):tree.insert(p,n)
tree.balance()
dist=1e5
for y in range(390,615):
 for x in range(610,329,-1):
  if trace(escort,ray(x,y)):
   point,idx,gap=tree.find((x,y,0))
   if gap<dist:dist=gap;pair=((x,y),points[idx])
   break
print("Nearest sampled edges (Supply right, deck left)",pair,dist)
