import bpy as b
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=b.context.scene
s.frame_set(820)
c=s.objects['Crown inspection']
o=s.objects['Mothership']
t=BVHTree.FromPolygons([v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
print('Mother dimensions',tuple(round(v/5000,2) for v in o.dimensions))
for y in [673,750,855,948]:
 for x in [279,390,513,646,1210]:
  v=c.matrix_world.to_quaternion()@Vector((x-960,540-y,-1920*c.data.lens/36))
  hit,_,idx,dist=t.ray_cast(o.matrix_world.inverted()@c.matrix_world.translation,v.normalized())
  if hit is None:continue
  f=o.data.polygons[idx]
  print((x,y),idx,tuple(round(h,2) for h in hit),o.data.materials[f.material_index].name,[o.vertex_groups[g.group].name for g in o.data.vertices[f.vertices[0]].groups])
