import bpy as b,json,numpy as np
from pathlib import Path
from mathutils import Vector as V
D=Path(__file__).resolve().parents[1];s=b.context.scene
mount=s.objects['Mothership'].parent
s.frame_set(820)
roster=json.loads((D.parent/'Triad-R5'/'R5-roster.json').read_text(encoding='utf8'))
assert len(roster['active'])==23 and '24' not in roster['active']
with b.data.libraries.load(str(D/'Vigil-24.blend'),link=False) as (cat,added):
 added.collections=[k for k in cat.collections if k.startswith('24   /')]
assert len(added.collections)==5
for g in added.collections:s.collection.children.link(g)
objects=[o for g in added.collections for o in g.objects]
hub=next(o for o in objects if o.get('舰号')=='24')
main=next(o for o in objects if o.name.startswith('01   /   深龙骨'))
main.parent=mount;main.location=(625,530,10);main.name='Vigil.24'
for k in hub.keys():main[k]=hub[k]
main['舰名']='望舒';main['舰首方向']='+Y';main['编队对位']='独立右前舰位';main['对舰编号']='';main['对舰状态']='未配对'
for o in objects:
 if o not in (main,hub):o.parent=main
 if o.type=='LIGHT':
  o.data.energy*=25e6;o.data.size*=5000
  if o.data.shape=='RECTANGLE':o.data.size_y*=5000
b.data.objects.remove(hub,do_unlink=True)
for mat in {m for o in main.children if o.type=='MESH' for m in o.data.materials}:
 for n in mat.node_tree.nodes:
  if n.type in ['PRINCIPLED_VOLUME','VOLUME_SCATTER']:
   n.inputs['Density'].default_value/=5000
   if n.type=='PRINCIPLED_VOLUME':n.inputs['Emission Strength'].default_value/=5000
s['在编数量']=24;s['修订']='R6 + 24 望舒';s['修订说明']='保留全部原舰与摄影机，24 在右前方独立编队。'
roster['count']=24;roster['active']['24']={'object':main.name,'role':'战略舰','design':'望舒','opposite':None,'pair':None,'offsetKm':[3125,2650,50]}
(D/'roster.json').write_text(json.dumps(roster,ensure_ascii=False,indent=2),encoding='utf8')
s.render.filepath='//fleet-frames/Keel-Vigil-'
b.context.preferences.filepaths.save_version=0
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
print('Added',main.name,len(main.children),'paths',set(b.utils.blend_paths()),flush=True)
assert not b.utils.blend_paths()
assert len([o for o in mount.children if o.type=='MESH'])==24 and not b.data.libraries
s.frame_set(820)
b.ops.wm.save_as_mainfile(filepath=str(D/'Keel-Vigil.blend'),compress=True,copy=True)
