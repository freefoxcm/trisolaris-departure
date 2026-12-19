import bpy as b
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sc=b.context.scene
sc.frame_set(820)
deps=b.context.evaluated_depsgraph_get()
lo=16000000
for name in ['低层云底','中层云脊','高层云顶']:
 o=sc.objects.get(name)
 if o is None:continue
 mm=o.evaluated_get(deps).data
 lengths=[v.co.length for v in mm.vertices]
 high=max(lengths);low=min(lengths)
 print(name,'elevation (km)',round((low-16000000)/1000,3),round((high-16000000)/1000,3))
 assert low>lo and high<16111000 and high-low>500
 lo=high
o=sc.objects['Mothership'];m=o.data
t=BVHTree.FromPolygons([v.co for v in m.vertices],[tuple(f.vertices) for f in m.polygons])
for x in (65,72,81,104,125,146):
 xy=(x,196.53)
 top=t.ray_cast(Vector((*xy,73)),Vector((0,0,-1)))[0]
 base=t.ray_cast(Vector((*xy,61.95)),Vector((0,0,1)))[0]
 if top is not None and base is not None:print('deck face',xy, round(top.z,3),round(base.z,3),round(top.z-base.z,3))
