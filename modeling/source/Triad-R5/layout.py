import bpy as b,math,sys,json
from mathutils import Vector as V,Matrix
from math import sin,cos,tau,pi,radians
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
# Canonical coordinates in metres. Stations are y, half-width, crown, keel, lateral offset.
def hulls(i,d=1,t=0):
 if i==0:
  return {
  'Core':[(-97,18,10,-11),(-79,24,14,-15),(-41,29,15,-17),(-2,26,14,-16),(28,21,11,-14),(62,15,6,-11),(92,11,2,-8),(106,6,0,-6),(108,3,-1,-4)],
  'Shoulder':[(-104,9,7,-7,35),(-96,13,11,-10,35),(-72,14,13,-12,34),(-32,15,12,-13,34),(-12,13,10,-12,33),(-6,10,7,-9,32)],
  'Jaw':[(-11,7,4,-10,23),(9,6,3,-10,24),(53,4,1,-8,17),(83,2,-1,-6,13)],
  'Bridge':[(-65,8,16,9),(-32,13,20,11),(6,12,19,10),(25,9.8,17,8),(37,7,12,6),(41,6,8,5)],
  'Prong':[(43,5,7,-3,8.7),(65,5,5,-4,7.4),(92,4,4,-3,6.5),(107,3,2,-3,5.1),(111,1.8,1,-2,4.8)]}
 if i==1:
  return {
  'Core':[(-80,9,8,-7),(-43,12,11,-10),(-18,14,11,-13),(23,19,9,-16),(72,18,9,-12),(100,12,7,-8)],
  'Mantle':[(2,19,15,-14),(19,32,18,-18),(47,37,18,-17),(79,32,15,-15),(96,26,11,-12),(104,18,7,-7)],
  'Bridge':[(-50,8,13,-2),(-27,13,17,0),(8,13,21,5),(42,11,22,10),(67,8,17,8)],
  'Pod':[(-88,13,12,-14,43),(-78,16,15,-16,43),(-54,16,14,-17,42),(-32,15,13,-14,41),(-23,10,10,-11,39)],
  'Rib':[(-73,6,4,-6,29),(-65,19,7,-10,28),(-53,17,6,-9,25),(-49,10,3,-5,24)]}
 return {
 'Core':[(-79,11,11,-6),(-58,17,15,-11),(-27,20,15,-12),(6,16,12,-11),(34,11,7,-10),(65,9,3,-12),(89,6,-1,-12),(95,4,-3,-10)],
 'Bridge':[(-67,7,18,8),(-45,12,22,11),(-12,11,20,7),(12,8,15,4),(22,6,9,0)],
 'Cheek':[(3,6,7,-8,15),(23,8,7,-10,14),(45,7,4,-11,12),(64,4,1,-10,10)],
 'Blade':[(-34,8,11,-5,66),(-16,11,7,-10,72),(7,9,1,-17,76),(38,6,-8,-21,80),(59,4,-14,-23,82),(68,2,-16,-22,83)]}
# x / y center / z center / half chord / half thickness, used with the span axis
def arc(t=0):
 return [(8,-54,6,17,7),(23,-54,9,19,9),(41,-52,11,16,9),(53,-48,11,15,9),(63,-35,6,18,8),(72,-19,0,17,7),(78,-3,-6,11,6)]
sides=['Shoulder','Prong','Jaw','Pod','Rib','Cheek','Blade']
def build_silhouette(i,t,fn):
 for tag,rows in hulls(i,1,t).items():
  for d in ([-1,1] if tag in sides else [0]):
   fn(tag,d,[(y,w,h,l,d*(x[0] if x else 0)) for y,w,h,l,*x in rows],False)
 if i==2:
  for d in [-1,1]:fn('Arch',d,[(x,w,z+h,z-h,y) for x,y,z,w,h in arc(t)],True)
def gpu(s):
 p=b.context.preferences.addons['cycles'].preferences
 p.compute_device_type='CUDA';ds=p.get_devices_for_type('CUDA')
 for d in ds:d.use=d.type=='CUDA'
 s.cycles.device='GPU' if any(d.use for d in ds) else 'CPU'
 s.render.engine='CYCLES';s.view_settings.view_transform='AgX'
 s.render.use_persistent_data=True
def pose(i,u):
 if u==2:return V([(.91,-1.16,.53),(.89,-1.29,.54),(.704,-1.4,.59)][i]).normalized(),[7,-4,-9][i]
 if u==3:return V([(-.95,-1.31,-.67),(-.82,1.19,-.66),(-.53,1.27,-.58)][i]).normalized(),[-7,9,4][i]
 a,c=[((-.87,1.18,.62),(-1.34,.87,.48)),((-.72,1.1,.61),(-1.01,.86,.52)),((-.61,1.18,.7),(-.9,1,.49))][i]
 return V(a).lerp(V(c),u).normalized(),[(-9,-4),(3,10),(-10,1)][i][0]*(1-u)+[(-9,-4),(3,10),(-10,1)][i][1]*u
def fit(i,u,points):
 vec,roll=pose(i,u)
 rot=(vec.to_track_quat('Z','Y').to_matrix()@Matrix.Rotation(radians(roll),3,'Z')).to_quaternion()
 pos=vec*[261,252,260][i]
 local=(points-np.array(pos))@np.array(rot.to_matrix())
 uv=-local[:,:2]/local[:,2:]
 low=uv.min(0);high=uv.max(0);cn=(low+high)/2
 scale=min(.888/(high[0]-low[0]),.464/(high[1]-low[1]))
 return pos,rot,float(scale*36),float(cn[0]*scale),float(cn[1]*scale)
def apply(cam,pose):
 cam.rotation_mode='QUATERNION'
 cam.location,cam.rotation_quaternion,cam.data.lens,cam.data.shift_x,cam.data.shift_y=pose
 cam.data.clip_end=1e7
 cam.data.sensor_fit='HORIZONTAL'
def outline(y,w,h,l,x):
 return [(x+w*a,y,l+(h-l)*f) for a,f in [(.61,1),(.9,.82),(1,.63),(1,.36),(.8,.14),(.5,0),(-.5,0),(-.8,.14),(-1,.36),(-1,.63),(-.9,.82),(-.61,1)]]
if __name__=='__main__':
 b.ops.wm.read_factory_settings(use_empty=True)
 s=b.context.scene;gpu(s);s.cycles.samples=1;s.cycles.max_bounces=1;s.cycles.use_denoising=False
 s.render.resolution_x=480;s.render.resolution_y=270;s.render.resolution_percentage=100
 lights=[]
 for v,e in [((-3,3,4),6),((1,-2,1),3.5)]:
  b.ops.object.light_add(type='SUN',location=v)
  o=b.context.object;o.rotation_euler=V(v).to_track_quat('Z','Y').to_euler();o.data.energy=e
 b.ops.object.camera_add();cam=s.camera=b.context.object
 (D/'block').mkdir(exist_ok=True)
 for i in range(3):
  vs=[];fs=[]
  def segment(tag,d,rows,span):
   first=len(vs)
   for j,row in enumerate(rows):
    a=len(vs)
    if i==1:row=(row[0],row[1],row[2],row[3],row[4])
    vs.extend([(y*d,x,z) if span else (x,y,z) for x,y,z in outline(*row)])
    if j:
     for k in range(12):fs.append((a-12+k,a-12+(k+1)%12,a+(k+1)%12,a+k))
   fs.extend([list(range(first,first+12))[::-1],list(range(a,a+12))])
  build_silhouette(i,0,segment)
  if i==1:vs=[(-x,-y,z) for x,y,z in vs]
  m=b.data.meshes.new('Hull');m.from_pydata(vs,[],fs);o=b.data.objects.new('Hull',m);s.collection.objects.link(o)
  for j in range(3):
   apply(cam,fit(i,j/2,np.array(vs)))
   s.render.filepath=str(D/'block'/('%02d.png'%(3*i+j)))
   b.ops.render.render(write_still=True)
  b.data.objects.remove(o,do_unlink=True)
