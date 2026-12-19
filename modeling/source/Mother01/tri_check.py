import bpy as b,bmesh,sys,numpy as np,itertools,json
from mathutils import Matrix,Vector as V
from mathutils.bvhtree import BVHTree
from pathlib import Path
s=b.context.scene;o=s.objects['Mothership']
D=Path(__file__).resolve().parent
L=sorted(list(b.data.collections['01  /  升降台 · 选中后 G Z'].objects),key=lambda v:v.name)
assert len(L)==3 and len([a for a in o.children if '机炮外观' in a.name])==6 and len([a for a in o.children if '激光炮外观' in a.name])==2
assert all(a.parent==o and a.location.z==72 for a in L)
dg=b.context.evaluated_depsgraph_get()
def geo(ob):
 bm=bmesh.new();bm.from_mesh(ob.evaluated_get(dg).data);bm.transform(ob.matrix_world)
 return bm
ts={};topo={};cols={}
for n in [o]+list(o.children):
 if n.type!='MESH':continue
 bm=bmesh.new();bm.from_mesh(n.data)
 errors=[sum(not e.is_manifold for e in bm.edges),sum(not v.is_manifold for v in bm.verts),sum(f.calc_area()<1e-9 for f in bm.faces),sum(not e.is_contiguous for e in bm.edges)]
 if any(errors):topo[n.name]=errors
 bm.free()
 if n in L:continue
 pts=np.array([n.matrix_world@V(p) for p in n.bound_box])
 if (pts.max(0)>[-48,303,22]).all() and (pts.min(0)<[48,598,76]).all():
  bm=geo(n);ts[n.name]=BVHTree.FromBMesh(bm);bm.free()
print('topo',topo,flush=True)
for index,obj in enumerate(L):
 bm=geo(obj);bm.faces.ensure_lookup_table()
 cnt={}
 steps=85 if 'quick' not in sys.argv else 8
 for k in range(steps):
  if k:bm.transform(Matrix.Translation((0,0,-42/(steps-1))))
  tr=BVHTree.FromBMesh(bm)
  for target,tree in ts.items():
   hits=tr.overlap(tree)
   if hits:
    if target not in cnt:print('COLLISION',obj.name,target,k,len(hits),[tuple(round(val,2) for val in bm.faces[h].calc_center_median()) for h,j in hits[:4]],flush=True)
    cnt[target]=cnt.get(target,0)+1
 if cnt:cols[obj.name]=cnt
 print('movement',obj.name,steps,cnt,flush=True);bm.free()
for states in itertools.product((30,72),repeat=3):
 for i,z in enumerate(states):L[i].location.z=z
 b.context.view_layer.update()
 assert all(abs(L[i].evaluated_get(dg).matrix_world.translation.z-v)<1e-4 for i,v in enumerate(states))
for j,item in enumerate(L):
 for z in [27,51,75,30]:
  item.location.z=z;b.context.view_layer.update()
  assert all(abs(v.evaluated_get(dg).matrix_world.translation.z-(min(72,max(z,30)) if i==j else v.location.z))<.0001 for i,v in enumerate(L))
 bm=geo(item);ts[item.name]=BVHTree.FromBMesh(bm);bm.free()
blocked={}
for x in [-18,-10,0,10,18]:
 for z in [30.4,31,36,44,52,55]:
  for nm,t in ts.items():
   hit=t.ray_cast((x,311,z),(0,1,0),280)[0]
   if hit:blocked[nm]=tuple(round(v,3) for v in hit)
print('passage',blocked,flush=True)
holes=[]
for y in np.arange(316,586,.25):
 h=max([hit.z for tree in ts.values() if (hit:=tree.ray_cast((0,y,35),(0,0,-1),21)[0]) is not None] or [0])
 if abs(h-30)>.3:holes.append((round(float(y),2),round(h,1)))
print('gaps',len(holes),holes[:34])
print('lifts',[(obj.name,list(obj.location)) for obj in L])
assert not blocked and not topo and not cols
print('PASS',flush=True)
