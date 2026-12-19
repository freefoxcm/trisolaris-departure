import bpy as b,numpy as np
s=b.context.scene
o=s.objects['Mothership']; m=o.data
print('scale',s.unit_settings.scale_length,o.matrix_world,o.matrix_local,o.parent.matrix_world, o.dimensions, len(m.vertices),len(m.polygons),list(o.vertex_groups.keys()))
print('view',s.view_settings.look,s.view_settings.exposure,s.use_nodes, s.world.name)
print('children',[(x.name,list(x.location),x.data.energy,x.data.shadow_soft_size) for x in o.children])
print('scene',[(x.name,x.type,tuple(round(i,1) for i in x.location),tuple(round(i,1) for i in x.scale)) for x in s.objects if not x.parent])
print('materials',[(i,k.name) for i,k in enumerate(m.materials)])
print('mods',[(x.name,x.type) for x in o.modifiers])
v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);v=v.reshape(-1,3)
print(v.min(0),v.max(0))
from mathutils.bvhtree import BVHTree
tree=BVHTree.FromObject(o,b.context.evaluated_depsgraph_get())
for sign in (1,-1):
 print('X',*['%5d'%i for i in range(0,311,20)])
 for y in range(-650,651,25):
  z=[]
  for x in range(0,311,20):
   a,n,i,d=tree.ray_cast((x,y,500*sign),(0,0,-sign))
   z.append('%5.1f'%a.z if a else '    -')
  print('%5d'%y,*z)
for a in m.materials[:3]:print(a.name,[(n.type,n.name) for n in a.node_tree.nodes])
