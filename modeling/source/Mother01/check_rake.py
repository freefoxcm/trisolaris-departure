import bpy as b,numpy as np
s=b.context.scene;o=s.objects['Mothership']
allpts=[]
for ob in [o]+list(o.children):
 if ob.type!='MESH' or not ob.matrix_world.is_identity:continue
 p=np.empty(len(ob.data.vertices)*3,np.float32);ob.data.vertices.foreach_get('co',p)
 p=p.reshape(-1,3);p=p[(p[:,1]>620)&(p[:,2]<-113)&(p[:,0]>=-.001)]
 if len(p):
  allpts.append(p)
  print(ob.name,len(p),p.min(0).round(),p.max(0).round())
  if len(p)<190:print(sorted(set((round(float(y)),round(float(z))) for x,y,z in p if z< -189)))
pts=np.vstack(allpts)
for z in range(-280,-121,10):
 a=pts[(pts[:,2]>=z)&(pts[:,2]<z+10)]
 if len(a)>0:print(z,a.min(0).round(),a.max(0).round())
