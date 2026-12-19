import bpy as b,numpy as np,math,random
from mathutils import Vector as V,Matrix
from math import sin,cos,pi,tau
from pathlib import Path
import sys,json
D=Path(__file__).resolve().parent
IDS=[('08','17'),('15','16'),('22','23')]
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
def ports(i,t):
 if i==0:return [(35*d,-104-3*t,0,6.94,52-4*t) for d in (-1,1)]+[(10*d,-97,-1,6.51,39+3*t) for d in (-1,1)]
 if i==1:return [(0,-107.5,0,6.29,48+3*t)]+[(11.62*d,-106.1,0,4.66,32-2*t) for d in (-1,1)]
 return [(0,-80,2,8.01,56-3*t)]+[(66*d,-56,3,5.69,39+2*t) for d in (-1,1)]
def gpu(s):
 p=b.context.preferences.addons['cycles'].preferences
 p.compute_device_type='CUDA'
 for d in p.get_devices_for_type('CUDA'):d.use=d.type=='CUDA'
 s.cycles.device='GPU'
 s.render.use_persistent_data=True
def rig(cam,i,xyz,root,mode):
 angles=[((-.99,1.14,.484),-7),((-.89,1.22,.64),5),((-.76,1.2,.597),-9)] if mode==0 else [((.82,-1.22,.493),7),((.91,-1.24,.519),-6),((.289,-1.38,.592),-6)] if mode==1 else [((-1.1,-1.12,-.572),-8),((-.86,1.32,-.501),6),((-.997,-1.24,-.54),4)] if mode==2 else [((-1.29,.95,.519),-12),((-1.22,.92,.558),7),((-1.16,.88,.671),-7)]
 u,roll=angles[i];p=V(u).normalized()*[284,269,277][i]
 rot=(p.to_track_quat('Z','Y').to_matrix()@Matrix.Rotation(math.radians(roll),3,'Z')).to_quaternion()
 a=(xyz-np.array(p))@np.array(rot.to_matrix())
 q=-a[:,:2]/a[:,2:];l=q.min(0);h=q.max(0);f=min(.903/(h[0]-l[0]),.476/(h[1]-l[1]))
 cam.rotation_mode='QUATERNION';cam.rotation_quaternion=rot;cam.location=p+root.location
 cam.data.lens=36*f;cam.data.shift_x=float((h[0]+l[0])*.5*f);cam.data.shift_y=float((h[1]+l[1])*.5*f);cam.data.dof.focus_distance=p.length-35
def fit(s,root,k,i,t):
 a=[]
 for o in root.children:
  if o.type!='MESH' or o.get('FX'):continue
  v=np.empty((len(o.data.vertices),3),np.float32);o.data.vertices.foreach_get('co',v.ravel());a.append(v)
 a.append(np.asarray([(x,y-r*.2-l,z) for x,y,z,r,l in ports(i,t)]))
 xyz=np.concatenate(a)
 for m,name in enumerate(('检查','反向','腹侧','流光')):
  if m==3:
   c=s.objects[k+' · 检查'];cam=b.data.objects.new(k+' · 流光',c.data.copy());s.collection.objects.link(cam)
  else:cam=s.objects[k+' · '+name]
  rig(cam,i,xyz,root,m)
def proof(s):
 gpu(s)
 s.cycles.samples=2;s.cycles.max_bounces=1;s.cycles.use_denoising=False;s.render.use_motion_blur=False
 s.render.resolution_percentage=25;s.render.use_compositing=False
 mat=b.data.materials.new('Clay');mat.use_nodes=True;s.view_layers[0].material_override=mat
 (D/'block').mkdir(exist_ok=True)
 for i,pair in enumerate(IDS):
  k=pair[0];root=next(o for o in s.objects if o.type=='EMPTY' and o.get('舰号')==k)
  fit(s,root,k,i,0)
  for j,(x,y,z,r,l) in enumerate(ports(i,0)):
   b.ops.mesh.primitive_cone_add(vertices=16,radius1=r*.68,radius2=.03,depth=l,location=root.location+V((x,y-l*.5,z)),rotation=(pi/2,0,0))
  for m,name in enumerate(('流光','反向')):
   s.camera=s.objects[k+' · '+name];s.render.filepath=str(D/'block'/f'{k}-{m}.png');b.ops.render.render(write_still=True)
if __name__=='__main__':proof(b.context.scene)
