import bpy as b, numpy as np, json
from pathlib import Path
s=b.context.scene
d=Path(__file__).parent
def coords(p):return tuple(round(x,4) for x in p)
with (d/'spec.txt').open('w',encoding='utf8') as out:
 for o in sorted([x for x in s.objects if x.name.startswith('Supply') and x.type=='MESH'],key=lambda x:x.name):
  m=o.data
  print(o.name,o.parent,o.matrix_world,o.matrix_basis,coords(o.dimensions),len(m.vertices),len(m.polygons),[a.name for a in o.modifiers],m.users,file=out)
  for c in o.children_recursive:print(c.name,c.type,coords(c.location),coords(c.dimensions),c.hide_render,file=out)
  p=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',p);p=p.reshape(-1,3)
  print(p.min(0),p.max(0),file=out)
  np.savez(d/(o.name+'.npz'),p=p,edges=np.array([e.vertices[:] for e in m.edges]),fm=np.array([(f.vertices[0],f.material_index) for f in m.polygons]))
  if o.name=='Supply':
   for j,mat in enumerate(m.materials):
    print(j,mat.name,file=out)
