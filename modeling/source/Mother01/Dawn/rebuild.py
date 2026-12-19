from pathlib import Path
import sys,time
root=Path(__file__).resolve().parent;D=root.parent
sys.path.insert(0,str(D));sys.path.insert(0,str(root))
import path_dawn,camera
__file__=str(D/'loft_refine.py')
src0=(D/'loft_refine.py').read_text(encoding='utf8')
exec(src0.split("rev=int")[0])
rev=int(sys.argv[sys.argv.index('--')+1])
camera.gpu()
film=coll('08  /  晨界 · 值守班');work=coll('01  /  机库 · 工位',film);hull=coll('02  /  腹甲与维修通道',film);lights=coll('03  /  实景光与尘雾',film);filmcam=coll('04  /  晨界镜头',film);light=lights
cams=path_dawn.install(s,filmcam)
def include(name):exec(compile((root/name).read_text(encoding='utf8'),str(root/name),'exec'),globals())
def material(name,color,metal,rough,wear):
 code=(D/'yard.py').read_text(encoding='utf8');sc=dict(b=b)
 exec(code[code.index('def paint('):code.index('M=list(m.materials)')],sc)
 M.append(sc['paint'](name,color,metal,rough,wear));return len(M)-1
def glowing(name,col,power):
 a=b.data.materials.new(name);a.use_nodes=True;q=a.node_tree.nodes['Principled BSDF'].inputs
 q['Base Color'].default_value=(*col,1);q['Emission Color'].default_value=(*col,1);q['Emission Strength'].default_value=power;M.append(a);return len(M)-1
def xyz(ob):
 a=np.empty(len(ob.data.vertices)*3,np.float32);ob.data.vertices.foreach_get('co',a);return a.reshape(-1,3)
def update(ob,P):
 ob.data.vertices.foreach_set('co',np.ascontiguousarray(P).ravel());ob.data.update()
def both():
 global side,tag
 for side,tag in [(1,'右舷'),(-1,'左舷')]:yield side
def weather(a,freq=1,bump=.015,amount=.5):
 nt=a.node_tree;n=nt.nodes;link=nt.links.new
 p=next((q for q in n if q.type=='BSDF_PRINCIPLED'),None)
 if not p:return
 def node(t,x,y):
  v=n.new('ShaderNode'+t);v.location=(x,y);return v
 def incoming(sock):return sock.links[0].from_socket if sock.is_linked else None
 uv=node('TexCoord',-1490,-920).outputs['Object']
 scale=node('VectorMath',-1260,-920);scale.operation='MULTIPLY';scale.inputs[1].default_value=(2.3,1.2,.43);link(uv,scale.inputs[0])
 def noise(sock,sz,y):
  v=node('TexNoise',-1040,y);v.inputs['Scale'].default_value=sz;v.inputs['Detail'].default_value=4.5;v.inputs['Roughness'].default_value=.655;link(sock,v.inputs[0]);return v.outputs[0]
 pattern=noise(scale.outputs[0],freq,-910);scratch=noise(uv,freq*42,-1280)
 col=node('ValToRGB',-783,-830);link(pattern,col.inputs[0]);r=col.color_ramp
 for v,w in zip(r.elements,[(.31,.23),(.63,1.14)]):v.position=w[0];v.color=(w[1],w[1],w[1],1)
 col0=r.elements.new(.428);col0.color=(.65,.618,.57,1)
 base=p.inputs['Base Color'];src=incoming(base)
 mix=node('MixRGB',-406,-845);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=amount
 if src:link(src,mix.inputs[1])
 else:mix.inputs[1].default_value=base.default_value
 link(col.outputs[0],mix.inputs[2]);link(mix.outputs[0],base)
 rough=p.inputs['Roughness'];old=incoming(rough)
 plus=node('Math',-327,-1138);plus.operation='ADD'
 if old:link(old,plus.inputs[0])
 else:plus.inputs[0].default_value=rough.default_value
 rem=node('MapRange',-735,-1155);link(pattern,rem.inputs[0])
 for i,v in enumerate([.37,.62,.16,-.093]):rem.inputs[1+i].default_value=v
 link(rem.outputs[0],plus.inputs[1]);link(plus.outputs[0],rough)
 bu=node('Bump',-418,-1400);bu.inputs['Distance'].default_value=bump;bu.inputs['Strength'].default_value=.32;link(scratch,bu.inputs['Height'])
 norm=incoming(p.inputs['Normal'])
 if norm:link(norm,bu.inputs['Normal'])
 link(bu.outputs[0],p.inputs['Normal'])
s.render.engine='CYCLES';s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.cycles.samples=20;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.045;s.cycles.adaptive_min_samples=6
s.cycles.max_bounces=5;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=3;s.cycles.volume_bounces=1
s.render.use_persistent_data=True;s.render.use_motion_blur=True;s.render.motion_blur_shutter=.44
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.compression=12
s.render.filepath='//master/Dawn-'
s.cycles.use_denoising=True;s.cycles.sample_clamp_indirect=3.1
s['版本']='晨界 | 第 %02d 轮'%rev
for count in range(1,rev+1):include('d%02d.py'%count)
b.context.view_layer.update()
if 'save' in sys.argv:
 s.frame_set(210);s.camera=cams[2]
 s['摄影']='24 fps · 1–72 机库，73–144 舰腹，145–240 轨道。'
 s['场景']='晨界 / 航空甲板平头双叉，三台独立升降。新增几何在 08 集合。'
 for a in b.context.screen.areas:
  if a.type=='VIEW_3D':
   v=a.spaces.active;v.overlay.show_overlays=False;v.clip_end=1e8;v.shading.color_type='MATERIAL';r=v.region_3d;r.view_perspective='CAMERA';r.view_camera_zoom=0;r.view_distance=1860;r.view_rotation=cams[2].rotation_quaternion;r.view_location=(0,399,-36)
 b.context.preferences.filepaths.save_version=0
 b.ops.wm.save_as_mainfile(filepath=str(root/'Dawn.blend'),compress=True,copy=True)
if 'preview' in sys.argv:
 folder=root/('R%02d'%rev);folder.mkdir(exist_ok=True)
 s.render.resolution_x=1280;s.render.resolution_y=720;s.cycles.samples=14
 for f in map(int,sys.argv[sys.argv.index('preview')+1:]):
  s.frame_set(f);s.camera=cams[0 if f<=72 else (1 if f<=144 else 2)]
  s.render.filepath=str(folder/f'{f:03}.png')
  b.ops.render.render(write_still=True)
