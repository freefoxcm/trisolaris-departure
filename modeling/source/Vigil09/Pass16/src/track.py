import bpy as b,hashlib,json,numpy as np
from pathlib import Path
D=Path(__file__).resolve().parents[1];s=b.context.scene
h=hashlib.sha256()
for f in range(1,229):
 s.frame_set(f);cam=s.camera
 h.update(np.asarray(cam.matrix_world,dtype='f').tobytes());h.update(np.array([cam.data.lens,cam.data.dof.focus_distance],dtype='f').tobytes())
print(h.hexdigest(),flush=True)
a=D/'original.sha'
if 'Pass16' in Path(b.data.filepath).stem:
 assert h.hexdigest()==a.read_text(encoding='utf8').strip()
 assert len([o for o in s.objects if o.type=='CAMERA'])==8
 print('MATCH 228',flush=True)
else:a.write_text(h.hexdigest(),encoding='utf8')
