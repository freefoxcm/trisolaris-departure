import bpy as b, numpy as np,json,os,sys,math
from pathlib import Path
from mathutils import Vector,Matrix
d=Path(__file__).resolve().parent
proj=d.parents[1];s=b.context.scene
root=b.data.objects['Mothership']
def check():
 assert len(root.children_recursive) in (321,324)
 for ob in [root,*root.children_recursive]:
  if ob.type=='MESH':
   assert all(not (a and a.name.startswith('B39 · 装甲')) or ob.data.uv_layers.get('B39_Surface') is not None for a in ob.data.materials)
 assert sum(i.name.startswith('B39') and bool(i.packed_file) for i in b.data.images)>=6
 assert len(s.objects['01 / 1 · 舷缘识别灯'].data.loop_triangles)==26172
 assert len(s.objects['右舷  /  弧翼 · 整体肩缘 1'].data.polygons)==3257
 print('MODEL OK',root['B39'],flush=True)
check()
if 'Keel-R11' in b.data.filepath:
 assert s.frame_current==1730 and len(s.timeline_markers)==8 and s.camera.name=='08 · 启航'
 other={ob.name:[ob.type,ob.data.name if ob.data else '',list(m.name if m else '-' for m in ob.data.materials) if ob.type in ('MESH','FONT') else [],ob.parent.name if ob.parent else '',len(ob.data.polygons) if ob.type=='MESH' else 0] for ob in s.objects if ob!=root and ob not in root.children_recursive}
 expect=json.loads((d/'unaffected.json').read_text(encoding='utf8'))
 assert other==expect,[k for k in other if other[k]!=expect.get(k)][:10]
 print('FLEET OK',len(other),len(s.objects),flush=True)
if '--' in sys.argv and 'verify' in sys.argv:raise SystemExit
s.frame_set(1)
# This step affects only an in-memory copy. The full saved fleet remains intact.
retain={root,*root.children_recursive,root.parent}
for ob in list(b.data.objects):
 if ob not in retain:b.data.objects.remove(ob,do_unlink=True)
s.timeline_markers.clear()
if s.sequence_editor:s.sequence_editor_clear()
s.render.use_sequencer=False;s.render.use_compositing=False;s.compositing_node_group=None
s.render.use_motion_blur=False
s.name='B39 · 晨界 / 母舰'
s.render.engine='CYCLES'
s.render.film_transparent=False
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=100
s.render.use_border=False;s.render.filepath='//B39-Render.png'
s.render.image_settings.color_depth='8'
s.cycles.samples=48;s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.037
s.cycles.max_bounces=5;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=3
s.cycles.sample_clamp_indirect=4;s.cycles.volume_bounces=0;s.cycles.transparent_max_bounces=10
s.cycles.device='GPU'
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=0.
def group(name):
 c=b.data.collections.new(name);s.collection.children.link(c);return c
rig=group('B39 / 单舰摄影机');light=group('B39 / 展示照明')
pal,cameras=json.loads((d/'recipe.json').read_text(encoding='utf8'))
names={1:'舰艏全景',8:'右舷斜后方',3:'正上方',4:'右舷',6:'主推进器',9:'舰腹',7:'高位俯瞰',10:'前甲板装甲',11:'主甲板',32:'舷灯特写',63:'右舷甲板',158:'舰桥',240:'甲板远景'}
for i,(eye,view,f) in cameras.items():
 k=int(i);name='B39-%03d · '%k+names[k]
 c=b.data.cameras.new(name);ob=b.data.objects.new(name,c);rig.objects.link(ob)
 c.lens=f*36;c.sensor_width=36;c.sensor_fit='HORIZONTAL'
 c.clip_start=.05 if k in (32,63) else 1. if k>=158 else 40.
 c.clip_end=24000
 mat=Matrix([view[0],view[1],[-x for x in view[2]]]).transposed().to_4x4()
 mat.translation=Vector(eye);ob.matrix_world=mat
 if k==1:s.camera=ob
def sun(name,dir,energy,rgb,angle):
 o=b.data.objects.new('B39 · '+name,b.data.lights.new(name,'SUN'));light.objects.link(o)
 o.rotation_euler=(-Vector(dir)).to_track_quat('-Z','Y').to_euler();o.location=Vector(dir).normalized()*1400
 o.data.energy=energy;o.data.angle=math.radians(angle);o.data.color=rgb
sun('日照 / 主光',(.98,-.41,1.13),4.15,(1.,.913,.81),3.5)
sun('斜向冷光',(-.412,.867,.311),1.56,(.78,.88,1.),7)
sun('侧后轮廓',(.33,.85,-.59),.88,(.56,.7,1.),9)
world=b.data.worlds.new('B39 · 恒星背景');world.use_nodes=True;s.world=world
t=world.node_tree;t.nodes.clear()
def add(kind,x,y):
 a=t.nodes.new('ShaderNode'+kind);a.location=(x,y);return a
def wire(a,i,bb,j):t.links.new(a.outputs[i],bb.inputs[j])
stars=add('RGB',-690,320)
stars.outputs[0].default_value=(0.,0.,0.,1.)
# Standalone inspection only. The fleet does not use the review star field.
bg=add('Background',-120,310);bg.inputs[1].default_value=.84
pl=add('MixRGB',-395,310);pl.blend_type='ADD';pl.inputs[0].default_value=1.;pl.inputs[2].default_value=(.007,.013,.024,1)
wire(stars,0,pl,1);wire(pl,0,bg,0)
fill=add('Background',-120,95);fill.inputs[0].default_value=(.49,.65,.92,1);fill.inputs[1].default_value=.26
ray=add('LightPath',-150,-115);mix=add('MixShader',135,300)
wire(ray,0,mix,0);wire(fill,0,mix,1);wire(bg,0,mix,2)
wire(mix,0,add('OutputWorld',385,300),0)
for ob in s.objects:
 ob.select_set(False)
for col in list(b.data.collections):
 if not col.all_objects:b.data.collections.remove(col)
b.context.view_layer.objects.active=root
root.select_set(True)
for scr in b.data.screens:
 for area in scr.areas:
  if area.type=='VIEW_3D':
   v=area.spaces.active;v.clip_start=.1;v.clip_end=50000
   v.region_3d.view_distance=1900;v.region_3d.view_location=(0,445,0)
   v.camera=s.camera;v.region_3d.view_perspective='CAMERA'
   v.overlay.show_overlays=False
   v.shading.type='SOLID';v.shading.color_type='MATERIAL'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(proj/'Mother01/Mothership-01-B39.blend'),compress=True,relative_remap=False)
print('SOLO',len(s.objects),s.camera.name)
