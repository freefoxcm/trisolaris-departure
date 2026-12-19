import bpy as b
from mathutils import Vector
from mathutils.bvhtree import BVHTree
o=b.data.objects['Mothership'];dag=b.context.evaluated_depsgraph_get()
trees=[(x.name,BVHTree.FromObject(x,dag),x) for x in [o]+[n for n in o.children if n.type=='MESH']]
for name,pts in [('外观检查',[(510,580),(513,579),(517,578),(522,577),(527,574),(536,570),(550,565),(560,560)]),('外观检查.002',[(810,481),(816,493),(833,452),(979,369),(138,456),(99,486),(143,416),(712,534),(531,510),(356,493),(239,452),(429,510)])]:
 c=b.data.objects[name]
 for x,y in pts:
  vec=c.matrix_world.to_quaternion()@Vector((x-640,360-y,-1280*c.data.lens/36))
  hit=[(d,nam,i,p,ob) for nam,t,ob in trees for p,n,i,d in [t.ray_cast(c.location,vec)] if p is not None]
  if hit:
   _,nam,i,p,ob=min(hit,key=lambda k:k[0]);print(x,y,nam,i,tuple(round(v,1) for v in p),ob.data.polygons[i].material_index if ob==o else '')
