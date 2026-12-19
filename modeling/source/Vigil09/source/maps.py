import bpy as b,json,numpy as np
from pathlib import Path
D=Path(__file__).resolve().parents[1]
s=b.context.scene;s.frame_set(820);mount=s.objects['Mothership'].parent
print(mount.name,mount.matrix_world,s.objects['Mothership'].location)
d={'matrix':np.array(mount.matrix_world).tolist(),'views':{},'ships':{}}
for name in ['Angle','Stern','Bow','Dolly']:
 o=s.objects['R3 '+name if name!='Dolly' else name];cam=o.data
 d['views'][name]=dict(world=np.array(o.matrix_world).tolist(),lens=cam.lens,shift=[cam.shift_x,cam.shift_y])
for o in mount.children:
 if o.type=='MESH':
  d['ships'][o['舰号']]=dict(box=np.array(o.bound_box).tolist(),location=list(o.location))
(D/'maps.json').write_text(json.dumps(d))
print(d['views']['Angle'])
