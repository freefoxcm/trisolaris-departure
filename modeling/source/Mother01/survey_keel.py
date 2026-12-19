import bpy as b,numpy as np
s=b.context.scene;o=s.objects['Mothership']
for ob in [o]+list(o.children):
 if ob.type!='MESH':continue
 bounds=np.array([ob.matrix_world@__import__('mathutils').Vector(u) for u in ob.bound_box])
 if bounds[:,1].max()<860:continue
 print(ob.name,bounds.min(0).round(),bounds.max(0).round(),ob.matrix_world.is_identity,flush=True)
 v=np.empty(len(ob.data.vertices)*3,np.float32);ob.data.vertices.foreach_get('co',v)
 p=v.reshape(-1,3);p=p[(p[:,1]>860)&(p[:,0]>0)&(p[:,2]>12)]
 if len(p)>300:
  for lo in [860,900,940,980,1020,1040,1060]:
   a=p[(p[:,1]>=lo)&(p[:,1]<(lo+40 if lo<1020 else lo+20))]
   if len(a):print(lo,len(a),a.min(0).round(1),a.max(0).round(1))
