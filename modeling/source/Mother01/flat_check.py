from pathlib import Path
import bpy as b,numpy as np
D=Path(__file__).resolve().parent
def points(ob):
 p=np.empty(len(ob.data.vertices)*3,np.float32);ob.data.vertices.foreach_get('co',p)
 return p.reshape(-1,3)
def gather():
 s=b.context.scene;o=s.objects['Mothership']
 return {ob.name:points(ob) for ob in [o]+list(o.children) if ob.type=='MESH' and ob.matrix_world.is_identity and '窄艏 ·' not in ob.name and max(v[1] for v in ob.bound_box)>801}
ref=gather()
b.ops.wm.open_mainfile(filepath=str(D/'Mothership-01-Arc.blend'))
arc=gather()
for name,P in ref.items():
 q=arc[name]
 print(name,len(P),len(q),'upper',sum(P[:,1]>802),sum(q[:,1]>802),P[:,1].max(),q[:,1].max(),flush=True)
