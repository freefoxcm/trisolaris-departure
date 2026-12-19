import bpy as b,math,sys
from pathlib import Path
from mathutils import Vector as V
D=Path(__file__).resolve().parents[1]
s=b.context.scene
def gpu():
 p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX'
 devices=p.get_devices_for_type('OPTIX')
 for d in devices:d.use=d.type=='OPTIX'
 s.cycles.device='GPU' if any(d.use for d in devices) else 'CPU'
 print(s.cycles.device,[d.name for d in devices],flush=True)
offset=V((1860,2270,293))
shots=[(1,60,'01   /   Dock 03',46,(101,67,.1),(98,46,-.3),(53,44,-1.5),(53,36,-1.9)),(61,132,'02   /   Umbra',50,(360,-740,285),(524,-655,350),(0,-109,1),(0,-72,0)),(133,228,'03   /   Vigil',46,(728,568,332),(928,535,410),(-18,-19,40),(-26,-32,44))]
def setup():
 s.frame_start=1;s.frame_end=shots[-1][1];s.render.fps=24;s.render.fps_base=1;s.timeline_markers.clear();cams=[]
 for st,en,n,lens,a,z,k,m in shots:
  d=b.data.cameras.new(n);o=b.data.objects.new(n,d);s.collection.objects.link(o);cams.append(o)
  d.lens=lens;d.clip_end=1e8;d.clip_start=.18;d.sensor_width=36;d.sensor_fit='HORIZONTAL';d.dof.use_dof=True;d.dof.aperture_fstop=2.4;d.dof.aperture_blades=9
  o.rotation_mode='QUATERNION'
  for f in range(st-2,en+3):
   u=(f-st)/(en-st);t=u+.046*math.sin(math.pi*u)
   pos=V(a).lerp(V(z),t);aim=V(k).lerp(V(m),t);o.location=pos;o.rotation_quaternion=(aim-pos).to_track_quat('-Z','Y');d.dof.focus_distance=(aim-pos).length
   for key in ('location','rotation_quaternion'):o.keyframe_insert(key,frame=f)
   d.dof.keyframe_insert('focus_distance',frame=f)
  s.timeline_markers.new(n,frame=st).camera=o
 s.camera=cams[0];s.frame_set(1);return cams
if __name__=='__main__':
 b.ops.wm.read_factory_settings(use_empty=True);s=b.context.scene
 s.render.engine='CYCLES';gpu();s.cycles.samples=2;s.cycles.max_bounces=1;s.cycles.use_denoising=False;s.render.use_persistent_data=True
 s.render.resolution_x=480;s.render.resolution_y=270;s.render.resolution_percentage=100
 def block(pos,dim,c=.3,m=False):
  b.ops.mesh.primitive_cube_add(size=1,location=V(pos)-(offset if m else V()))
  o=b.context.object;o.scale=dim
  a=b.data.materials.new('block');a.use_nodes=True;a.node_tree.nodes.get('Principled BSDF').inputs[0].default_value=(c*.79,c*.88,c,1);o.data.materials.append(a)
 block((0,330,0),(414,940,106),.22,True);block((0,405,56),(570,460,44),.52,True);block((-35,416,123),(119,192,128),.14,True)
 for q in [-1,1]:
  block((q*133,853,0),(204,451,108),.69,True)
  block((q*33,170,13),(42,241,23),.53)
  block((q*55,-191,0),(78,172,66),.25)
  for z in [-18,18]:block((q*54,38,z),(24,84,15),.42)
 block((0,0,-4),(94,582,28),.16)
 block((0,-145,28),(63,233,34),.37);block((0,-164,52),(44,69,18),.17)
 block((50,40,-1),(6,69,22),.08);block((54,40,-8),(28,74,2),.39);block((54,41,-3),(6,7,8),.57)
 for y in (23,57):block((57,y,0),(13,4,26),.57)
 for pos,pow in [((3,3,4),4),((2,-4,1),1.3)]:
  b.ops.object.light_add(type='SUN',location=pos);o=b.context.object;o.data.energy=pow;o.rotation_euler=(-V(pos)).to_track_quat('-Z','Y').to_euler()
 setup()
 for i,f in enumerate(range(1,229,6)):
  s.frame_set(f);s.render.filepath=str(D/'previz'/('%03d.png'%i));b.ops.render.render(write_still=True)
