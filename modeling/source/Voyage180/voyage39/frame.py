import bpy as b
from pathlib import Path
d=Path(__file__).resolve().parent
s=b.context.scene
assert len(s.objects['Mothership'].children_recursive)==324
assert all(i.packed_file for i in b.data.images if i.source=='FILE')
for ob in s.objects:
 if ob.type=='CAMERA' and ob.name.startswith(('B39-008','B39-003','B39-004','B39-006')):ob.data.lens*=.904
 if ob.type=='CAMERA':ob.data.display_size=.4
s.cycles.samples=16
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(d.parents[1]/'Mother01/Mothership-01-B39.blend'),compress=True,relative_remap=False)
print('CAMERA OK')
