import bpy as b,bmesh,numpy as np,json
from mathutils import Vector
s=b.context.scene;O=s.objects;s.frame_set(820)
for name in ('Mothership','Vigil.24','Relay.25'):
 r=O[name];parts=[]
 for o in [r]+list(r.children):
  if o.type=='FONT':print('FONT',o.name,o.data.body)
  if o.type!='MESH' or '尾流' in o.name or '薄雾' in o.name:continue
  a=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',a)
  p=a.reshape(-1,3)@np.array(o.matrix_world.to_3x3(),dtype='f').T/5000+np.array(o.matrix_world.translation-r.matrix_world.translation,'f')/5000
  parts.append(p)
  if '舰号' in o.name:print(o.name,[m.name for m in o.data.materials],len(o.data.vertices))
 p=np.concatenate(parts)
 print(name,p.min(0),p.max(0),np.ptp(p,axis=0),flush=True)
 if name=='Relay.25':continue
 np.save('R8-'+name+'.npy',p)
 a=np.arange(512)*2.39996323;z=np.linspace(-1,1,len(a));h=np.sqrt(1-z*z)
 q=np.stack((h*np.cos(a),h*np.sin(a),z)).astype('f')
 pts=np.concatenate([batch[np.unique((batch@q).argmax(0))] for batch in np.array_split(p,max(1,len(p)//9000))])
 pts=pts[np.unique((pts@q).argmax(0))]
 bm=bmesh.new()
 for v in pts:bm.verts.new(v)
 bmesh.ops.convex_hull(bm,input=list(bm.verts));bm.normal_update()
 print('VOL',name,len(pts),bm.calc_volume(),bm.calc_volume(signed=True),flush=True);bm.free()
print('camera path')
for f in range(1,1801,200):
 s.frame_set(f);print(f,tuple(round(v,1) for v in (s.camera.matrix_world.translation-O['Mothership'].matrix_world.translation)/5000))
