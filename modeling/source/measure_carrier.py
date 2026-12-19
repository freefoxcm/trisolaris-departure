"""Measure line-of-sight separation without rendering images."""
import bpy as b
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=b.context.scene
s.frame_set(820)
root=b.data.objects['Mothership']
escort=b.data.objects['Escort.007']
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
xb,yb=zip(*[project(escort.matrix_world@Vector(q)) for q in escort.bound_box])
gaps=[]
for x in range(int(min(xb)),int(max(xb)+1),2):
 first=next((y for y in range(int(min(yb)),int(max(yb))+1) if trace(escort,ray(x,y))),None)
 if first:
  last=next((y for y in range(int(max(yb))+50,300,-1) if trace(root,ray(x,y))),None)
  if last:gaps.append(first-last-1)
print('At frame 820 sampled vertical gaps in px over',len(gaps),'columns', (min(gaps),max(gaps)) if gaps else 'none')
for name in ('Dolly','Island inspection','Crown inspection'):
 if name not in b.data.objects:continue
 c=s.objects[name]
 pt=[project(root.matrix_world@Vector(p)) for p in root.bound_box]
 print(name, 'Camera focal length',c.data.lens)
