import bpy as b
from pathlib import Path
s=b.context.scene
for o in s.objects:
 if o.type=='MESH' and o.data.library_weak_reference:
  old=o.data;name=old.name
  o.data=old.copy()
  assert old.users==0
  b.data.meshes.remove(old)
  o.data.name=name
print('External paths',len(b.utils.blend_paths()))
assert not b.utils.blend_paths() and not b.data.libraries
target=Path('Keel-R1-Fleet.blend').resolve()
assert not target.exists()
b.ops.wm.save_as_mainfile(filepath=str(target),copy=True)
