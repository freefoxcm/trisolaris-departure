from pathlib import Path
import sys,json,numpy as np,math
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from cameras import *
s=b.context.scene;O=b.data.objects;s.frame_set(1)
mount=O['Mothership'].parent
mount.animation_data_clear();mount.location=(0,0,0);mount.scale=(1,1,1)
mount.name='三体舰队 · 共动坐标系 / 米'
s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
s.timeline_markers.clear()
for o in list(s.objects):
 if o.type=='CAMERA':O.remove(o,do_unlink=True)
old=O['Mothership']
top=b.data.collections['01 · 弧光 · 平头双叉甲板']
assert set(top.all_objects)==set([old]+list(old.children_recursive))
for o in list(old.children_recursive)+[old]:O.remove(o,do_unlink=True)
for g in list(top.children):b.data.collections.remove(g)
b.data.collections.remove(top)
b.data.orphans_purge(do_recursive=True)
rows=[q for q in json.loads((D/'index.json').read_text(encoding='utf8'))['objects'] if (q[0]=='Mothership' or q[2]=='Mothership') and q[1]!='CAMERA']
with b.data.libraries.load(str(D.parent/'Mother01/Dawn/Dawn.blend'),link=False) as (fr,to):
 to.objects=[o[0] for o in rows]
g=b.data.collections.new('01 · 晨界 / 弧光');s.collection.children.link(g)
groups={}
for ob,row in zip(to.objects,rows):
 tag=row[9][0]
 if tag not in groups:
  groups[tag]=b.data.collections.new(tag);g.children.link(groups[tag])
 groups[tag].objects.link(ob)
 assert ob.type!='MESH' or len(ob.data.polygons)==row[-1]
m=O['Mothership'];m.parent=mount;m.matrix_parent_inverse=Matrix.Identity(4)
m['舰号']='01';m['舰名']='弧光 · 晨界'
b.data.orphans_purge(do_recursive=True)
for lib in list(b.data.libraries):
 if not lib.users_id:b.data.libraries.remove(lib)
for bank in [b.data.meshes,b.data.materials,b.data.lights,b.data.curves,b.data.node_groups,b.data.collections,b.data.fonts]:
 for old in list(bank):
  if not old.library_weak_reference:continue
  label=old.name;new=old.copy();old.user_remap(new)
  if not isinstance(old,b.types.VectorFont):old.name='Temp '+label;new.name=label
  if old.use_fake_user:old.use_fake_user=False
b.data.orphans_purge(do_recursive=True)

print('Links',set(b.utils.blend_paths()),len(b.data.libraries),flush=True)
assert not b.utils.blend_paths() and not b.data.libraries

s.frame_set(1);b.context.view_layer.update()
for k in ['预留舰位','审核机位','镜头说明','美术说明','修订说明','特效']:
 if k in s:del s[k]
s['修订']='R11 · 远航';s['比例说明']='局部单位一米。采用舰队共动坐标，行星相对编队后退。'
s['镜头说明']='8 个镜头 · 30 秒 / 60 fps · 1–1800'
s['作品']='三体舰队 · 远航'
s.render.engine='CYCLES';s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.165
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.use_motion_blur=True;s.render.motion_blur_shutter=.43
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=9;s.render.filepath='//frames/Sea-'
s.cycles.samples=32;s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.035;s.cycles.adaptive_min_samples=6;s.cycles.max_bounces=5;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=3;s.cycles.volume_bounces=1
s.cycles.sample_clamp_indirect=3.1;s.render.use_persistent_data=True
for name,typ,pos,dim,en,anim in json.loads((D/'dawn.json').read_text(encoding='utf8'))['top']:
 if typ=='LIGHT':O[name].data.energy=en
O['Sun'].data.angle=.011
for name in ['Sphere','低层云底','中层云脊','高层云顶','高层大气']:
 planet=O[name];base=planet.location.copy()
 planet.animation_data_clear()
 for f in (0,450,900,1350,1801):
  t=(f-1)/60
  planet.location=base+V((-2550*t,-6770*t-110*t*t,-920*t))
  planet.keyframe_insert('location',frame=f)
seen=set();lit=set()
for k,v in roster.items():
 o=O[v['object']]
 assert o.parent==mount
 if k=='01':continue
 for a in [o]+list(o.children_recursive):
  if a.type=='LIGHT' and a.data not in lit:
   d=a.data;lit.add(d)
   if d.animation_data and len(d.animation_data.drivers):
    for f in d.animation_data.drivers:
     if f.data_path=='energy':f.driver.expression='('+f.driver.expression+')/25000000'
   elif d.type!='SUN':d.energy/=25e6
   if d.type=='AREA':
    d.size/=5000
    if d.shape in ['RECTANGLE','ELLIPSE']:d.size_y/=5000
   elif d.type!='SUN':d.shadow_soft_size/=5000
   if d.use_custom_distance:d.cutoff_distance/=5000
  if a.type!='MESH':continue
  if hasattr(a,'cycles') and hasattr(a.cycles,'volume_step_size') and a.cycles.volume_step_size>10:a.cycles.volume_step_size/=5000
  for mat in a.data.materials:
   if not mat or not mat.node_tree or mat in seen:continue
   seen.add(mat);nt=mat.node_tree
   vol=any(x.type=='OUTPUT_MATERIAL' and x.inputs['Volume'].is_linked for x in nt.nodes)
   for n in list(nt.nodes):
    if n.type in ('BUMP','AMBIENT_OCCLUSION') and not n.inputs['Distance'].is_linked:
     inp=n.inputs['Distance']
     if inp.default_value>2:inp.default_value/=5000
    if not vol:continue
    for prop in (['Density','Emission Strength'] if n.type in ['PRINCIPLED_VOLUME','VOLUME_SCATTER','VOLUME_ABSORPTION'] else ['Strength'] if n.type=='EMISSION' else []):
     if prop not in n.inputs:continue
     a0=n.inputs[prop]
     if not a0.is_linked:a0.default_value*=5000
     else:
      q=nt.nodes.new('ShaderNodeMath');q.operation='MULTIPLY';q.inputs[1].default_value=5000;q.location=(n.location.x-188,n.location.y-76)
      nt.links.new(a0.links[0].from_socket,q.inputs[0]);nt.links.new(q.outputs[0],a0)
cams=install(s)
for a in b.context.screen.areas:
 if a.type=='VIEW_3D':
  v=a.spaces.active;v.clip_start=.025;v.clip_end=1e8;v.overlay.show_overlays=False;v.use_local_camera=False;v.region_3d.view_perspective='CAMERA';v.region_3d.view_distance=1000
s.frame_set(1720);s.camera=cams[-1];b.context.view_layer.update()
for k,r in roster.items():
 o=O[r['object']];assert (o.matrix_world.translation-origin[k]).length<.02,(o.name,o.matrix_world.translation)
print('READY',len(s.objects),len(lit),len(seen),s.camera.name,flush=True)
b.ops.wm.save_as_mainfile(filepath=str(D/'Metric.blend'),copy=True,compress=True)
