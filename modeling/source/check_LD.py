import bpy as b,numpy as np
from pathlib import Path
def coords(o,world=False):
 v=np.empty(len(o.data.vertices)*3,np.float32)
 o.data.vertices.foreach_get('co',v)
 a=v.reshape(-1,3)
 if world:a=a@np.array(o.matrix_world.to_3x3()).T+np.array(o.matrix_world.translation)
 return a
def sort(a):return a[np.lexsort(a.T)]
def meshes():return {o.name:coords(o) for o in b.context.scene.objects if o.type=='MESH'}
m=meshes()
ref=b.data.objects['Strike.001']
a=coords(ref)
groups=[[v.index for v in ref.data.vertices if (any(g.group==j for g in v.groups) if j else not any(g.group>=2 for g in v.groups))] for j in [0,2,3,4,5,6,7,8,9]]
b.ops.wm.open_mainfile(filepath=str(Path('Strike-07-LD.blend').resolve()))
s=b.context.scene
parts=[o for o in s.objects if o.type=='MESH']
assert len(parts)==9
for o,ids in zip(parts,groups):
 error=np.abs(coords(o,True)-a[ids]).max()
 print(o.name,len(ids),error)
 assert error<.0001 and not o.hide_render and o.visible_get()
assert s.camera and s.camera.data.lens>100
b.ops.wm.open_mainfile(filepath=str(Path('Keel-LD-rebuilt.blend').resolve()))
for k,v in meshes().items():
 if not np.array_equal(v,m[k]):
  print(k,'max sorted delta',np.abs(sort(m[k])-sort(v)).max())
  assert not k.startswith(('Strike','Escort','Supply','Watch','Mother'))
print('OK')
