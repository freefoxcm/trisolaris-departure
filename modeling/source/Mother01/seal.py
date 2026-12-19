# Close open source skins using a thin inner wall, without welding adjacent plates together.
import bmesh
bm=bmesh.new();bm.from_mesh(m)
bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.000055)
def discard():
 bad=[f for f in bm.faces if f.calc_area()<1e-9]
 if bad:bmesh.ops.delete(bm,geom=bad,context='FACES')
 wire=[e for e in bm.edges if e.is_wire]
 if wire:bmesh.ops.delete(bm,geom=wire,context='EDGES')
 loose=[v for v in bm.verts if not v.link_edges]
 if loose:bmesh.ops.delete(bm,geom=loose,context='VERTS')
discard()
# Subdivide the large span above the buried trunk and deform it into a recessed floor
edges=set()
for f in bm.faces:
 a=f.calc_center_median()
 if -68<a.y<184 and abs(a.x)<150 and a.z>30 and f.calc_area()>80 and min(abs(v.co.x) for v in f.verts)<165:
  edges.update(e for e in f.edges if e.calc_length()>25)
if edges:
 bmesh.ops.subdivide_edges(bm,edges=list(edges),cuts=11,use_grid_fill=True)
for v in bm.verts:
 x,y,z=v.co
 if abs(x)<41 and -16<y<114 and 22<z<68:
  w=min(1,(41-abs(x))/12,(y+16)/22,(114-y)/20,(z-22)/15,(68-z)/8)
  v.co.z-=max(0,z-34)*w*.935
bm.normal_update()
border={e.link_faces[0] for e in bm.edges if e.is_boundary}
live=set(border)
while border:
 f=border.pop()
 for e in f.edges:
  for n in e.link_faces:
   if n not in live:live.add(n);border.add(n)
print('skin faces',len(live),flush=True)
bmesh.ops.solidify(bm,geom=list(live),thickness=.009)
discard()
boundary=[e for e in bm.edges if e.is_boundary]
if boundary:bmesh.ops.holes_fill(bm,edges=boundary,sides=0)
discard()
boundary=[e for e in bm.edges if e.is_boundary]
if boundary:
 bmesh.ops.dissolve_degenerate(bm,edges=boundary,dist=.00007)
 discard()
edges={e for e in bm.edges if e.is_boundary}
while edges:
 edge=min(edges,key=lambda e:e.index);edges.remove(edge);loop=[edge];v=edge.verts[1]
 seen={edge.verts[0]:0}
 while v not in seen:
  seen[v]=len(loop)
  nxt=next((n for n in v.link_edges if n in edges),None)
  if nxt is None:break
  loop.append(nxt);edges.remove(nxt);v=nxt.other_vert(v)
 if v not in seen:continue
 edges.update(loop[:seen[v]]);loop=loop[seen[v]:]
 verts={v for e in loop for v in e.verts}
 center=sum((v.co for v in sorted(verts,key=lambda n:n.index)),__import__('mathutils').Vector())/len(verts)
 center+=__import__('mathutils').Vector((.00233,.00341,.00412))
 new=bm.verts.new(center)
 for e in loop:
  f=bm.faces.new([e.verts[0],e.verts[1],new]);f.material_index=e.link_faces[0].material_index
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
bm.normal_update()
from collections import Counter
print('topology',Counter(len(e.link_faces) for e in bm.edges),sum(not e.is_contiguous for e in bm.edges),flush=True)
bm.to_mesh(m);bm.free();m.update()
