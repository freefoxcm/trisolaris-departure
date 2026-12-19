from pathlib import Path
import bpy as b,json
from mathutils import Vector as V
D=Path(__file__).resolve().parent
s=b.context.scene;root=s.objects['Mothership'].parent
rows=json.loads((D.parent/'R3-roster.json').read_text(encoding='utf8'))
vac=rows['vacant'].pop('08')
with b.data.libraries.load(str(D/'Egret-08.blend'),link=False) as (src,dst):dst.collections=[k for k in src.collections if k.startswith('08  ')]
for c in dst.collections:s.collection.children.link(c)
allparts=[o for c in dst.collections for o in c.objects]
main=next(o for o in allparts if o.name.startswith('主桅 / 承力内胆'))
main.name='Relay';main.parent=root;main.location=vac['localXYZ']
for o in allparts:
 if o!=main:o.parent=main
 if o.type=='LIGHT':
  o.data.energy*=25e6;o.data.size*=5000;o.data.size_y*=5000
main['舰种']='通讯舰';main['舰名']='三体舰队 · 08 白鹭';main['舰号']='08';main['编队对位']=vac['pair'];main['对舰编号']=vac['opposite'];main['对舰状态']='17 空置'
s['修订']='R4 · 08 白鹭入列';s['在编数量']=18;s['修订说明']='右前方加入 08 号通讯舰，保留 17 号空位。';s['预留舰位']=json.dumps(rows['vacant'],ensure_ascii=False)
rows['active']['08']={'object':main.name,'role':'通讯舰','opposite':vac['opposite'],'pair':vac['pair'],'offsetKm':vac['offsetKm']};rows['count']=18
rows['active']=dict(sorted(rows['active'].items()))
(D/'R4-roster.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
cam=b.data.cameras.new('08 inspection');o=b.data.objects.new(cam.name,cam);s.collection.objects.link(o);o.parent=root
off=V((455,1052,209));o.location=main.location+off;o.rotation_euler=(V((0,0,-61))-off).to_track_quat('-Z','Y').to_euler();cam.lens=46;cam.clip_end=1e8;cam.clip_start=100;cam.dof.use_dof=True;cam.dof.focus_distance=off.length*5000
for f in [1,820,1800]:
 s.frame_set(f);delta=(main.matrix_world.translation-s.objects['Mothership'].matrix_world.translation)/1000;print('offset',f,delta);assert (delta-V(vac['offsetKm'])).length<.01
s.frame_set(820)
assert len([o for o in s.objects if o.parent==root and o.type=='MESH'])==18
b.data.orphans_purge(do_recursive=True)
for lib in list(b.data.libraries):
 print('source',lib.name,lib.users);print('refs',set(b.utils.blend_paths()))
 print('linked',list(lib.users_id)[:10],len(lib.users_id))
 if not lib.users_id:b.data.libraries.remove(lib)
assert not b.data.libraries and not any(i.filepath and not i.packed_file for i in b.data.images)
assert all(p.endswith('Egret-08.blend') for p in b.utils.blend_paths())
b.ops.wm.save_as_mainfile(filepath=str(D/'Keel-R4.blend'),compress=True)
