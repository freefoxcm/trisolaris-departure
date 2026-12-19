import bpy as b,sys,numpy as np,bmesh,json
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from pathlib import Path
D=Path(__file__).resolve().parent
s=b.context.scene;o=s.objects['Mothership'];lift=b.context.view_layer.objects.active
assert lift.name.startswith('L01') and len([v for v in o.children if '机炮外观' in v.name])==4
dg=b.context.evaluated_depsgraph_get()
def geom(x):
 bm=bmesh.new();bm.from_mesh(x.evaluated_get(dg).data);bm.transform(x.matrix_world)
 return bm
def tree(x):
 bm=geom(x);t=BVHTree.FromBMesh(bm);bm.free();return t
ts={}
for obj in [o]+list(o.children):
 if obj.type!='MESH' or obj==lift:continue
 vs=np.array([obj.matrix_world@V(p) for p in obj.bound_box])
 if (vs.max(0)>[-46,383,23]).all() and (vs.min(0)<[46,519,73]).all():ts[obj.name]=tree(obj)
print('selected',lift.name,'stationary',list(ts),flush=True)
def set_z(z):
 lift.location.z=z;b.context.view_layer.update()
 effective=lift.evaluated_get(dg).matrix_world.translation.z
 assert abs(effective-min(72,max(z,30)))<1e-5
for z in [12,81,72]:set_z(z)
bm=geom(lift)
errors={}
for i in range(85):
 if i:bm.transform(__import__('mathutils').Matrix.Translation((0,0,-.5)))
 t=BVHTree.FromBMesh(bm)
 for name,u in ts.items():
  hit=t.overlap(u)
  if hit:
   if name not in errors:
    bm.faces.ensure_lookup_table();print('overlap',i,name,len(hit),[str(bm.faces[f].calc_center_median()) for f,j in hit[:6]])
   errors.setdefault(name,[]).append(i)
bm.free()
print('travel',[(k,len(v),min(v),max(v)) for k,v in errors.items()])
for z in [30,40,58,72]:
 set_z(z);h=tree(lift).ray_cast((0,451,90),(0,0,-1))[0].z
 assert abs(h-z)<.11
 print('elevation',h)
for obj in [o]+[v for v in o.children if v.type=='MESH']:
 bm=bmesh.new();bm.from_mesh(obj.data)
 row=[sum(not e.is_manifold for e in bm.edges),sum(not v.is_manifold for v in bm.verts),sum(f.calc_area()<1e-9 for f in bm.faces),sum(not e.is_contiguous for e in bm.edges)]
 if any(row):print('mesh',obj.name,row)
 bm.free()
print('height',[(x,y,round(ts[o.name].ray_cast((x,y,180),(0,0,-1))[0].z,2)) for x,y in [(202,317),(202,387),(207,576),(-202,330),(-202,496),(-207,564)]])
assert not errors
print('PASS')
