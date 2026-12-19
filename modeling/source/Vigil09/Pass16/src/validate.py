import bpy as b
from pathlib import Path
import hashlib,json
s=b.context.scene;s.frame_set(101)
c={o.name:[o.data.lens,o.data.dof.focus_distance,[list(r) for r in o.matrix_world]] for o in s.objects if o.type=='CAMERA' and o.name.startswith(("24 A ","24 B ","24 C ","24 D "))}
assert len(c)==4
print("STILLS",hashlib.sha256(json.dumps(c,sort_keys=True).encode()).hexdigest())
print('Paths',list(b.utils.blend_paths()),'Motion Blur',s.render.use_motion_blur)
print('MATERIALS',len(b.data.materials),'Lights',len(b.data.lights))
