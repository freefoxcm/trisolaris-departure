import bpy as b,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
d=Path(__file__).parent
s=b.context.scene;r=s.objects['Mothership']
print('units',s.unit_settings.system,s.unit_settings.scale_length)
(d/'fleet-source.json').write_text(json.dumps({o.name:[o.type,o.parent.name if o.parent else None,o.data.name if o.data else None,len(o.data.polygons) if o.type=='MESH' else 0,[a.name if a else '-' for a in o.data.materials] if o.type=='MESH' else [],o.hide_render] for o in s.objects},ensure_ascii=False),encoding='utf8')
s.frame_set(1);deps=b.context.evaluated_depsgraph_get()
print(r.matrix_world)
for j in (1,-1):
 trees=[]
 for o in r.children_recursive:
  if o.type!='MESH' or not o.name.startswith('右舷'):continue
  if ('上掠翼' if j==1 else '下掠翼') not in o.name and not (o.name.endswith(' '+str(j)) and ('弧翼' in o.name or '翼面' in o.name or '翼根' in o.name or '回掠翼' in o.name)):continue
  M=r.matrix_world.inverted()@o.matrix_world
  trees.append((BVHTree.FromObject(o,deps),M.inverted(),M))
 def hit(p,v,axis):
  a=[]
  for tr,m,M in trees:
   q=tr.ray_cast(m@Vector(p),m.to_3x3()@Vector(v))[0]
   if q is not None:a.append((M@q)[axis])
  return sorted(a,key=lambda x:x*v[axis])
 y0=357 if j==1 else 302
 with (d/f'profile{j}.txt').open('w') as fp:
  for axis in (1,-1):
   print('t',*range(180,441,10),file=fp)
   for t in range(-310,1,10):
    a=[]
    for x in range(180,441,10):
     h=hit((x,y0+t,axis*400),(0,0,-axis),2)
     a.append('%4d'%round(h[0]) if h else '   .')
    print('%4d'%t,*a,file=fp)
