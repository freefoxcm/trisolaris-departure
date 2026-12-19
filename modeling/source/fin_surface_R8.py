import bpy as b,numpy as np
from mathutils import Vector as V
s=b.context.scene;s.frame_set(820);r=s.objects['Vigil.26'];S=5000
d=V((-1.16,1.06,.81)).normalized();dist=3950;pts=np.load('R7-points.npz')['24']*3
rot=d.to_track_quat('Z','Y').to_matrix()
p=(pts-np.array(d)*dist)@np.array(rot).T.T
q=-p[:,:2]/p[:,2:]
low=q.min(0);high=q.max(0);mid=(low+high)*.5;scale=min(np.array([1630,925])/(high-low))
for c in r.children:
 if "尾流" in c.name:c.hide_viewport=True
b.context.view_layer.update()
deps=b.context.evaluated_depsgraph_get()
for x,y in [(1248,250),(1247,253),(1250,250),(1244,252),(1249,254),(1240,253),(1235,255),(1232,257),(1225,260),(1220,265),(1210,267),(1200,268),(1198,270),(1190,273)]:
 u,v=mid+np.array((x-960,540-y))/scale
 v0=rot@V((u,v,-1)).normalized()
 ok,loc,no,idx,o,mat=s.ray_cast(deps,r.matrix_world.translation+d*dist*S,v0)
 print(x,y,o.name if ok else 'miss',tuple(round(v,2) for v in (r.matrix_world.inverted()@loc)))
