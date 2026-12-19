import bpy as b
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=b.context.scene;s.frame_set(820)
o=s.objects['Mothership']
m=o.data
bvh=BVHTree.FromPolygons([v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons])
for cam,points in [('Crown inspection',[(695,529),(720,520),(755,506),(840,449),(892,409),(527,583),(706,732),(1041,390)]),('Bow inspection',[(1443,525),(1466,546),(1459,788),(1523,797),(1380,791)])]:
 c=s.objects[cam]
 for x,y in points:
  v=c.matrix_world.to_quaternion()@Vector((x-960,540-y,-1920*c.data.lens/36))
  hit,_,idx,dist=bvh.ray_cast(o.matrix_world.inverted()@c.matrix_world.translation,v.normalized())
  if hit is None:continue
  f=m.polygons[idx];mt=m.materials[f.material_index]
  print((x,y),idx,tuple(round(h,2) for h in hit),mt.name,f.material_index, f.use_smooth, [tuple(round(z,2) for z in m.vertices[w].co) for w in f.vertices][:2])
