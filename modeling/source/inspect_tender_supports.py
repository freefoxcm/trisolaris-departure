import bpy as b
from mathutils import Vector
from math import radians,cos,sin
from mathutils.bvhtree import BVHTree
o=b.data.objects['Mothership'];m=o.data
pads=[];bases=[]
target=o.vertex_groups['05 · 标线与作业艇'].index
for f in m.polygons:
 if not any(g.group==target for g in m.vertices[f.vertices[0]].groups): continue
 if f.material_index==24 and abs(f.center.z-72.73)<.001 and f.normal.z>.999: pads.append(tuple(f.vertices))
 if f.material_index==34 and 72.66<f.center.z<72.703 and f.normal.z<-.999: bases.append(tuple(f.vertices))
vs=[v.co.copy() for v in m.vertices]
deck=BVHTree.FromPolygons(vs,pads)
print('Pad faces and base faces',len(pads),len(bases))
assert len(bases)==24
checks=0;gaps=[]
for face in bases:
 for n in face:
  p=vs[n];hit=deck.ray_cast(p+Vector((0,0,1)),Vector((0,0,-1)))[0]
  assert hit is not None and -.08<hit.z-p.z<.08 and hit.z>=p.z,(n,p,hit)
  gaps.append(hit.z-p.z);checks+=1
print('All support sole vertices on pad footprints',checks,'contact allowance in model units',min(gaps),max(gaps))
