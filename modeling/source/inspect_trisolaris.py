import bpy as bpy,math
from mathutils import Vector
sc=bpy.context.scene
assert sc['舰队名称']=='三体舰队'
globe=bpy.data.objects[next(o.name for o in sc.objects if o.type=='MESH' and o.data.materials[0].name=='Cirrus')]
ships0=[o for o in sc.objects if o.type=='MESH' and o.parent]
sc.frame_set(1)
planet=globe.matrix_world.translation
gap=min((o.matrix_world.translation-planet).length-max((o.matrix_world@Vector(p)-o.matrix_world.translation).length for p in o.bound_box) for o in ships0)-16051000-875000
assert gap>0
print('Min clearance bound km',gap/1000)
print('Scene',sc.name,ships0[0].parent.name)
sc.frame_set(1799)
exec(compile(open('check_mantle.py',encoding='utf-8-sig').read(),'check_mantle.py','exec'))
from mathutils.bvhtree import BVHTree
trees={o:BVHTree.FromPolygons([v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons]) for o in ships}
matches={}
for f in range(1,1801,15):
 s.frame_set(f)
 c=s.camera;eye=c.matrix_world.translation
 inv=c.matrix_world.inverted()
 for target in ships:
  if target.name=='Mothership':continue
  tr=target.matrix_world.translation
  for offset in (-.32,0,.32):
   pt=tr+Vector((0,offset*target.dimensions.y,0))
   q=inv@pt
   if q.z>=0 or abs(q.x)>-q.z*18/33 or abs(q.y)>-q.z*18/33*9/16:continue
   d=(pt-eye).normalized()
   for hull0 in ships:
    if hull0==target:continue
    start=(eye-hull0.matrix_world.translation)/5000
    if trees[hull0].ray_cast(start,d,(pt-eye).length/5000)[0] is not None:
     if trees[target].ray_cast((eye-tr)/5000,d)[0] is not None:
      matches.setdefault((hull0.name,target.name),set()).add(f)
print('Occlusion samples',[(pair,len(times),min(times),max(times)) for pair,times in matches.items()])
