import bpy as b,numpy as np
from pathlib import Path
D=Path(__file__).resolve().parents[1]
s=b.context.scene;root=next(o for o in s.objects if o.get('舰号')=='24')
points=[]
for m in root.children:
 if m.type!='MESH':continue
 a=np.empty(len(m.data.vertices)*3,np.float32);m.data.vertices.foreach_get('co',a)
 points.append(a.reshape(-1,3)@np.array(m.matrix_world.to_3x3()).T+np.array(m.matrix_world.translation))
np.save(D/'local.npy',np.concatenate(points))
