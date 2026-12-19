from pathlib import Path
import bpy as b,numpy as np,json
D=Path(__file__).resolve().parents[1]
s=b.context.scene;s.frame_set(820)
mount=s.objects['Mothership'].parent
arr={}
for o in mount.children:
 if o.type!='MESH':continue
 points=[]
 for m in [o]+[c for c in o.children if c.type=='MESH']:
  a=np.empty(len(m.data.vertices)*3,np.float32);m.data.vertices.foreach_get('co',a)
  points.append(a.reshape(-1,3)@np.array(m.matrix_world.to_3x3()).T+np.array(m.matrix_world.translation))
 pts=np.concatenate(points)
 for key in ['Angle','Stern','Bow']:
  c=s.objects['R3 '+key];cam=c.data
  p=(pts-np.array(c.location))@np.array(c.matrix_world.to_3x3())
  pix=(-p[:,:2]/p[:,2:]*cam.lens/36-[cam.shift_x,cam.shift_y])*[1920,-1920]+[960,540]
  theta=np.arange(48)*np.pi/48
  ray=np.stack([np.cos(theta),np.sin(theta)])
  spans=[chunk@ray for chunk in np.array_split(pix,max(1,len(pix)//8192))]
  arr[key+o['舰号']]=np.array([np.min([a.min(0) for a in spans],axis=0),np.max([a.max(0) for a in spans],axis=0)])
np.savez(D/'supports.npz',**arr)
