import bpy as b, math
from mathutils import Vector as V
from pathlib import Path
D=Path(__file__).resolve().parent
s=b.context.scene
def pose(j,u):
 t=u+.075*math.sin(math.pi*u)
 def mix(a,c):return V(a).lerp(V(c),t)
 if j==0:
  return mix((288,-135,6.2),(304,-84,12)),mix((222,-101,2.4),(222,-77,2.6)),42
 if j==1:
  return mix((82,-285,156),(203,-289,222)),mix((0,42,59),(0,88,67)),48
 return mix((1170,-806,625),(1560,-622,1145)),mix((0,252,21),(0,343,29)),46
def setup():
 s.frame_start=1;s.frame_end=288;s.render.fps=24;s.render.fps_base=1
 s.timeline_markers.clear()
 cams=[]
 for j,(st,en,name) in enumerate([(1,84,'01 · 夜班'),(85,180,'02 · 中脊'),(181,288,'03 · 近地轨道')]):
  c=b.data.cameras.new(name);cam=b.data.objects.new(name,c);s.collection.objects.link(cam)
  c.sensor_width=36;c.sensor_fit='HORIZONTAL';c.clip_end=100000000;c.clip_start=.2;c.dof.use_dof=True;c.dof.aperture_fstop=2.8;c.dof.aperture_blades=9
  cam.rotation_mode='QUATERNION'
  for f in range(st-2,en+3):
   a,t,c.lens=pose(j,(f-st)/(en-st))
   cam.location=a;cam.rotation_quaternion=(t-a).to_track_quat('-Z','Y');c.dof.focus_distance=(t-a).length
   for prop in ['location','rotation_quaternion']:cam.keyframe_insert(prop,frame=f)
   c.dof.keyframe_insert('focus_distance',frame=f)
  s.timeline_markers.new(name,frame=st).camera=cam;cams.append(cam)
 s.camera=cams[0];s.frame_set(1)
 return cams
def gpu():
 p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX'
 ds=p.get_devices_for_type('OPTIX')
 for d in ds:d.use=d.type=='OPTIX'
 s.cycles.device='GPU' if any(d.use for d in ds) else 'CPU'
 print('DEVICE',s.cycles.device,[d.name for d in ds])
if __name__=='__main__':
 b.ops.wm.read_factory_settings(use_empty=True)
 s=b.context.scene
 s.render.engine='CYCLES';gpu();s.cycles.samples=2;s.cycles.max_bounces=1;s.cycles.use_denoising=False;s.render.use_persistent_data=True
 s.render.resolution_x=480;s.render.resolution_y=270;s.render.resolution_percentage=100
 def block(x,y,z,w,h,d,col=.32):
  b.ops.mesh.primitive_cube_add(size=1,location=(x,y,z))
  o=b.context.object;o.scale=(w,h,d)
  a=b.data.materials.new('proxy');a.use_nodes=True;a.node_tree.nodes.get('Principled BSDF').inputs[0].default_value=(col*.8,col*.91,col,1);o.data.materials.append(a)
 block(0,280,0,260,630,97)
 for q in (-1,1):
  block(q*172,8,0,51,332,67,.17)
  block(q*213,8,0,35,332,1,.18)
  block(q*228,18,24,12,286,17)
  block(q*228,18,-24,12,286,17)
  for y in [-130,-74,-46,10,95,150]:block(q*229,y,0,12,3,33)
  block(q*99,840,35,174,458,69,.6);block(q*152,415,24,294,270,94,.45)
  block(q*132,398,64,104,410,16,.68)
  block(q*69,54,57,59,156,22,.45)
 block(-132,50,64,115,305,16,.6);block(-34,433,125,105,110,110,.22)
 block(0,115,70,63,128,31,.21)
 block(216,-95,4,20,15,6,.21);block(225,-85,3,4,6,6,.5)
 for pos,power in [((3,3,4),4),((2,-4,1),1.5)]:
  b.ops.object.light_add(type='SUN',location=pos);o=b.context.object;o.data.energy=power;o.rotation_euler=(-V(pos)).to_track_quat('-Z','Y').to_euler()
 cams=setup()
 (D/'prev').mkdir(exist_ok=True)
 for f in range(1,289,6):
  s.frame_set(f);s.render.filepath=str(D/'prev'/('%03d.png'%f));b.ops.render.render(write_still=True)
 print('PREV COMPLETE')
