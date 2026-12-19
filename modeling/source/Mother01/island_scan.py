import bpy as b,numpy as np
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
s=b.context.scene;o=s.objects['Mothership'];m=o.data
s.frame_set(268)
coords=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',coords);coords=coords.reshape(-1,3)
idx=np.full(len(m.vertices),-1,np.int32)
for v in m.vertices:
 for g in v.groups:idx[v.index]=g.group
for i,grp in enumerate(o.vertex_groups):
 a=coords[idx==i]
 print(i,grp.name,len(a),a.min(0),a.max(0))
 if grp.name.startswith('03'):tower=i
 if grp.name.startswith('舰背主'):crown=i
links=np.empty(len(m.edges)*2,'i');m.edges.foreach_get('vertices',links);links=links.reshape(-1,2)
for i in [tower,crown]:
 e=links[(idx[links[:,0]]==i)^(idx[links[:,1]]==i)];print('mixed',i,len(e))
x,y,z=coords.T
for l,h in [(130,291),(292,511)]:
 mask=(abs(x)<58)&(y>l)&(y<h)&(z>72.05)
 for i in np.unique(idx[mask]):
  a=coords[(idx==i)&mask];print(l,i,len(a),a.min(0),a.max(0))
for y0 in [180,200,205,210,220,235]:
 for z0 in (80,156):
  p=world_to_camera_view(s,s.camera,V((0,y0,z0)));print(y0,z0,round(1280*p.x),round(720*(1-p.y)))
for c in o.children:
 if c.type=='LIGHT' and 150<c.location.y<620 and abs(c.location.x)<78:print(c.name,list(c.location))
 if c.type=='MESH':
  a=np.empty(len(c.data.vertices)*3,'f');c.data.vertices.foreach_get('co',a);a=a.reshape(-1,3)
  x,y,z=a.T;mask=(abs(x)<62)&(y>123)&(y<511)&(z>63)
  if mask.any():print(c.name,mask.sum(),a[mask].min(0),a[mask].max(0))
