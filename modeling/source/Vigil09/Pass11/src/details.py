from mathutils.bvhtree import BVHTree
random.seed(724)
# Taper the outboard edges of both folded shoulders about the neutral plane.
for o in root.children:
 if o.type!='MESH' or not ('外张肩翼' in o.name or '艏肩导流翼' in o.name):continue
 for vtx in o.data.vertices:
  x,y,z=vtx.co
  if abs(x)>64 and 35<y<122:
   f=min(1,(abs(x)-64)/32)
   vtx.co.z=15.6+(z-15.6)*(1-.46*f)
   vtx.co.x=x-copysign(f*2.3,x)
 o.data.update()
def buildhull():
 b.context.view_layer.update()
 dg=b.context.evaluated_depsgraph_get()
 allv=[];polys=[]
 for o in root.children:
  if o.type!='MESH' or o.display_type=='WIRE':continue
  if o not in list(fore.objects) and not ('艏肩' in o.name):continue
  obj0=o.evaluated_get(dg);mesh=obj0.data;off=len(allv)
  allv.extend([v.co.copy() for v in mesh.vertices]);polys.extend([tuple(id0+off for id0 in f.vertices) for f in mesh.polygons])
 return BVHTree.FromPolygons(allv,polys)
surface=buildhull()
def height(x,y):
 p,n,i,d=surface.ray_cast(V((x,y,80)),-Z,165)
 return p.z if p else -35
