import bpy as b, math,sys
from mathutils import Vector as V,Quaternion
from math import pi,sin,cos,radians as rad
from pathlib import Path
D=Path(__file__).resolve().parent
s=b.context.scene
def gpu():
 p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX'
 for d in p.get_devices_for_type('OPTIX'):d.use=d.type=='OPTIX'
 s.cycles.device='GPU'
def init():
 global s
 b.ops.wm.read_factory_settings(use_empty=True)
 s=b.context.scene;s.render.engine='CYCLES';gpu()
 s.unit_settings.system='METRIC'
 s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
 s.frame_start=1;s.frame_end=216;s.render.fps=24;s.render.use_persistent_data=True
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
 s.render.use_motion_blur=True;s.render.motion_blur_shutter=.32
 s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=12
 s.cycles.samples=32;s.cycles.use_denoising=True;s.cycles.max_bounces=5
 s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=3;s.cycles.volume_bounces=1
 s.cycles.sample_clamp_indirect=6
def pose(j,t):
 t=t+.044*sin(pi*t)
 if j==0:
  a=V((-32+35*t,47+6*t,-25-5*t));q=V((-13+6*t,11,-32+1*t));lens=43;roll=-6+3*t
 if j==1:
  az=rad(102-24*t);q=V((4-7*t,2,13+7*t));a=q+V((cos(az)*264,sin(az)*264,91-40*t));lens=41;roll=-11+4*t
 if j==2:
  az=rad(86-13*t);q=V((-79+14*t,0,-61+2*t));a=q+V((cos(az)*(1120+112*t),sin(az)*(1120+112*t),149+62*t));lens=47;roll=-12+5*t
 return a,q,lens,roll
def cameras():
 cams=[]
 for j,(st,en,name) in enumerate([(1,64,'I    /   交班后'),(65,132,'II   /   上行链路'),(133,216,'III  /   右舷前哨')]):
  d=b.data.cameras.new(name);o=b.data.objects.new(name,d);s.collection.objects.link(o)
  d.clip_start=.15;d.clip_end=5e7;d.sensor_fit='HORIZONTAL';d.dof.use_dof=True;d.dof.aperture_fstop=2.4;d.dof.aperture_blades=9
  o.rotation_mode='QUATERNION'
  for f in range(st-2,en+3):
   a,q,d.lens,roll=pose(j,(f-st)/(en-st));o.location=a;o.rotation_quaternion=(q-a).to_track_quat('-Z','Y')@Quaternion((0,0,1),rad(roll))
   d.dof.focus_distance=(q-a).length
   o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_quaternion',frame=f);d.dof.keyframe_insert('focus_distance',frame=f)
  s.timeline_markers.new(name,frame=st).camera=o;cams.append(o)
 s.camera=cams[0];s.frame_set(1)
 return cams
main=[(-264,-4,1,1),(-245,-4,3,2),(-150,-6,7,4),(-88,-9,10,7),(-70,-11,14,9),(-56,-12,13,10),(-49,-12,10,8),(-44,-12,13,10),(-25,-11,14,10),(5,-10,14,10),(57,-8,12,8),(95,-5,8,6),(132,-2,3,2),(141,-1,1,1)]
aux=[(-74,37,1,1),(-48,38,3,2),(-26,38,6,4),(-11,38,9,6),(10,38,8,6),(62,37,6,4),(104,35,2,1.5),(112,35,.6,.5)]
if __name__=='__main__':
 init();cams=cameras();s.render.resolution_percentage=25;s.cycles.samples=2;s.cycles.use_denoising=False;s.cycles.max_bounces=1;s.render.use_motion_blur=False
 def proxy(v,f):
  m=b.data.meshes.new('block');m.from_pydata(v,[],f);s.collection.objects.link(b.data.objects.new('block',m))
 def sweep(p):
  v=sum(p,[]);n=len(p[0]);proxy(v,[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for k in range(n) for i in range(len(p)-1)])
 for profile,y in [(main,0),(aux,-6)]:
  sweep([[(x+w*cos(i*pi/8),y+d*sin(i*pi/8),z) for i in range(16)] for z,x,w,d in profile])
 sweep([[(r*cos(rad(i)),r*sin(rad(i)),z) for r,z in [(83,1),(102,5),(102,2),(83,-6)]] for i in range(120,453,2)])
 def block(a,w):
  b.ops.mesh.primitive_cube_add(size=1,location=a);o=b.context.object;o.scale=w;return o
 block((-10,10,-32),(22,5,12));block((0,0,-2),(176,6,7))
 block((13,-3,-30),(9,8,64)).rotation_euler.y=.84
 for a,w in [((-1240,-1200,0),(600,1220,240)),((-740,-180,-85),(295,232,54)),((-800,400,0),(54,102,29))]:block(a,w)
 b.ops.object.light_add(type='SUN',location=(0,0,440));o=b.context.object;o.data.energy=7;o.rotation_euler=V((-.5,-.7,-.6)).to_track_quat('-Z','Y').to_euler()
 s.world=b.data.worlds.new('Void');s.world.color=(.09,.12,.17)
 (D/'block').mkdir(exist_ok=True)
 for f in range(1,217,6):
  s.frame_set(f);s.render.filepath=str(D/'block'/('%03d.png'%f));b.ops.render.render(write_still=True)
