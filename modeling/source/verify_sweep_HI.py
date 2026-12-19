import bpy as b,math,json,numpy as np
from mathutils import Vector,Matrix
s=b.context.scene
q={}
for n in (20,21):
 o=b.data.objects['Radar.%02d'%n];ship=o.parent
 assert o.parent.name.startswith('Watch')
 def xyz(mesh):
  a=np.empty(3*len(mesh.vertices),dtype='f');mesh.vertices.foreach_get('co',a);return a.reshape(-1,3)
 m=o.data;m.calc_loop_triangles()
 ar=xyz(m);f=xyz(ship.data)
 ids=np.empty(len(m.loop_triangles)*3,dtype=np.int32);m.loop_triangles.foreach_get('vertices',ids)
 tri=ar[ids.reshape(-1,3)][:,:,[0,2]];ctr=tri.mean(axis=1)
 radialMin=float(np.min((tri*ctr[:,None,:]).sum(axis=-1)/np.linalg.norm(ctr,axis=1)[:,None]))
 aligned=(f-np.array(o.location)) @ np.array(Matrix.Rotation(math.radians(14),3,'X'))
 outer=float(np.max(np.linalg.norm(aligned[:,[0,2]],axis=1)))
 assert radialMin>outer+10
 q[n]=[round(x*5,3) for x in (radialMin,outer,radialMin-outer,ar[:,0].max()-ar[:,0].min(),f[:,1].max()-f[:,1].min())]
 q[n]+=[len(m.polygons),len(ship.data.polygons)]
def values(o):
 return [o.rotation_euler.y]+[next(node for node in mat.node_tree.nodes if node.type=='VALUE').outputs[0].default_value for mat in list(o.data.materials)[-3:]]
seq={20:[],21:[]}
for frame in range(1,1801):
 s.frame_set(frame)
 for n in (20,21):
  o=b.data.objects['Radar.%02d'%n];seq[n].append(values(o))
  axis=o.rotation_euler.to_matrix()@Vector((0,1,0))
  assert abs(axis.z-math.sin(math.radians(14)))<1e-5
for n in (20,21):
 arr=np.array(seq[n]);delta=np.diff(arr,axis=0)
 print('Sweep',n,arr[0],arr[-1],delta.min(axis=0),delta.max(axis=0))
 assert (np.abs(delta)>1e-4).all() and np.max(abs(delta-delta.mean(axis=0)))<.00001
 q[n].append([arr[0].tolist(),arr[-1].tolist()])
print('SWEEP_QA '+json.dumps(q,default=float))
