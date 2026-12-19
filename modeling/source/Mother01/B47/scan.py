import bpy as b, numpy as np, json,sys
from mathutils import Vector
from pathlib import Path
d=Path(__file__).parent;s=b.context.scene
r=s.objects['Mothership']
def rec(o):
 return [o.type,o.parent.name if o.parent else None,o.data.name if o.data else None,len(o.data.polygons) if o.type=='MESH' else 0,[a.name if a else '-' for a in o.data.materials] if o.type=='MESH' else [],o.hide_render]
(d/(('fleet' if 'Keel' in Path(b.data.filepath).name else 'solo')+'-source.json')).write_text(json.dumps({o.name:rec(o) for o in s.objects},ensure_ascii=False),encoding='utf8')
s.frame_set(1)
print(r.matrix_world,r.keys())
with (d/'spec.txt').open('w',encoding='utf8') as fp:
 for j,o in enumerate([r,*sorted(r.children_recursive,key=lambda a:a.name)]):
  if o.type!='MESH':continue
  M=r.matrix_world.inverted()@o.matrix_world
  p=np.array([M@Vector(q) for q in o.bound_box]);mn=p.min(0);mx=p.max(0)
  if mn[1]>580:continue
  print(j,o.name,len(o.data.vertices),' '.join('%.1f'%x for x in [*mn,*mx]),o.hide_render,file=fp)
  if '弧' in o.name or '甲板' in o.name or '整体肩缘' in o.name or j==0 or max(abs(mn[0]),abs(mx[0]))>252:
   m=o.data;m.calc_loop_triangles()
   np.savez(d/f'm{j}.npz',p=np.array([M@v.co for v in m.vertices]),t=np.array([f.vertices[:] for f in m.loop_triangles],int),a=np.array([f.material_index for f in m.loop_triangles]),name=o.name)
