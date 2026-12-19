"""B39: one continuous animated camera on the integrated Blender ship."""
import bpy as b,sys,json,math,os,time
from pathlib import Path
from mathutils import Vector,Matrix
d=Path(__file__).resolve().parent;s=b.context.scene
label,percent,samples,*take=sys.argv[sys.argv.index('--')+1:]
folder=d/label;folder.mkdir(exist_ok=True)
P,stars=json.loads((d/'camera.json').read_text())
assert len(s.objects['Mothership'].children_recursive)==324
assert all(i.packed_file for i in b.data.images if i.source=='FILE')
p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX'
cards=p.get_devices_for_type('OPTIX')
for gpu in cards:gpu.use=gpu.type=='OPTIX'
assert any(x.use and x.type=='OPTIX' for x in cards)
def sunrig():
 # The three discs are at infinity. Let the ship occult them directly.
 t=s.world.node_tree
 def node(kind,x,y):
  a=t.nodes.new('ShaderNode'+kind);a.location=(x,y);return a
 def link(a,i,c,j):t.links.new(a.outputs[i],c.inputs[j])
 bg=next(a for a in t.nodes if a.type=='BACKGROUND' and a.inputs[0].is_linked)
 bg.inputs[1].default_value=.70
 orig=bg.inputs[0].links[0].from_node
 orig.location=(-1500,850)
 tc=node('TexCoord',-2400,450)
 for i,(axis,radius,rgb) in enumerate(zip(stars,[.0127,.0074,.00482],[(1.,.575,.214),(.64,.79,1.),(1.,.265,.047)])):
  y=-i*760+440
  a=node('VectorMath',-2110,y);a.operation='DISTANCE';link(tc,'Generated',a,0);a.inputs[1].default_value=axis
  v=node('MapRange',-1900,y);v.interpolation_type='SMOOTHSTEP'
  v.inputs[1].default_value=radius*.88;v.inputs[2].default_value=radius*1.024;v.inputs[3].default_value=[35.,29.,13.][i];v.inputs[4].default_value=0.
  link(a,'Value',v,0)
  for j,(factor,weight) in enumerate([(2.02,1.55),(8.8,.131)]):
   yy=y-280-j*194
   n=node('Math',-1870,yy);n.operation='MULTIPLY';n.inputs[1].default_value=-1/(radius*factor);link(a,'Value',n,0)
   m=node('Math',-1680,yy);m.operation='EXPONENT';link(n,0,m,0)
   add=node('Math',-1460+j*200,yy);add.operation='MULTIPLY_ADD';add.inputs[1].default_value=weight;link(m,0,add,0);link(v,0,add,2);v=add
  mul=node('VectorMath',-1020,y-115);mul.operation='SCALE';mul.inputs[0].default_value=rgb;link(v,0,mul,'Scale')
  add=node('VectorMath',-806+i*177,y-40);add.operation='ADD';link(orig,0,add,0);link(mul,0,add,1);orig=add
 link(orig,0,bg,0)
 # A subtle warm edge on the carrier, emerging as the bridge is revealed.
 sun=b.data.lights.new('B39 / 恒星侧逆光','SUN');ob=b.data.objects.new(sun.name,sun);s.collection.objects.link(ob)
 ob.rotation_euler=(-Vector([-.654,.755,.113])).to_track_quat('-Z','Y').to_euler()
 sun.color=(1.,.60,.33);sun.angle=.091
 for k,e in [(0,.085),(72,.085),(132,2.0),(174,3.4),(239,2.22),(287,1.61)]:
  sun.energy=e;sun.keyframe_insert('energy',frame=k+1)
def animation():
 data=b.data.cameras.new('B39 • Opening');cam=b.data.objects.new(data.name,data);s.collection.objects.link(cam);s.camera=cam
 data.clip_start=.12;data.clip_end=40000;data.sensor_width=36.;data.sensor_fit='HORIZONTAL'
 cam.rotation_mode='QUATERNION'
 prev=None
 for k,eye,view,focal in P:
  cam.location=eye
  w=Matrix([view[0],view[1],[-v for v in view[2]]]).transposed().to_quaternion()
  if prev is not None and w.dot(prev)<0.:w.negate()
  prev=w.copy()
  cam.rotation_quaternion=w
  data.lens=focal*36
  cam.keyframe_insert('location',frame=k+1)
  cam.keyframe_insert('rotation_quaternion',frame=k+1)
  data.keyframe_insert('lens',frame=k+1)
 s.frame_start=1;s.frame_end=288;s.render.fps=24;s.render.fps_base=1.
 s.frame_set(1)
if not s.camera.name.startswith('B39 • Opening'):
 sunrig();animation()
s.cycles.device='GPU';s.render.use_persistent_data=True
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=int(percent)
s.cycles.samples=int(samples);s.cycles.use_denoising=True;s.cycles.denoiser='OPTIX'
s.cycles.use_animated_seed=False;s.cycles.sample_clamp_direct=24.
s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=2;s.cycles.volume_bounces=0
s.cycles.volume_step_rate=2.;s.cycles.volume_max_steps=110
s.cycles.use_adaptive_sampling=False
s.render.use_motion_blur=True;s.render.motion_blur_shutter=.345
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=1
s.render.use_sequencer=False;s.render.filepath=str(folder/'f')
s.view_settings.exposure=-.12
print('ENGINE',s.render.engine,s.cycles.denoiser,len(s.objects),flush=True)
if take[0]=='film':
 s.render.filepath='//frames/f'
 b.context.preferences.filepaths.save_version=0
 b.ops.wm.save_as_mainfile(filepath=str(d/'B39-Opening.blend'),compress=True,relative_remap=False)
 s.render.filepath=str(folder/'f')
 s.render.use_overwrite=False;s.render.use_placeholder=False
 def done(scene,*a):
  print('FRAME',scene.frame_current,round(time.time()-zero,1),flush=True)
 b.app.handlers.render_write.append(done)
 zero=time.time()
 b.ops.render.render(animation=True)
else:
 for k in map(int,take):
  s.frame_set(k+1)
  s.render.filepath=str(folder/f'f{k+1:04d}.png')
  start=time.time();b.ops.render.render(write_still=True)
  print('DONE',k,round(time.time()-start,2),flush=True)
