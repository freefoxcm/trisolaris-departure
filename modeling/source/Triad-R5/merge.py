import bpy as b,numpy as np,sys,json,itertools
from pathlib import Path
from mathutils import Matrix,Vector
D=Path(__file__).parent
s=b.context.scene
assert s['修订'].startswith('R3')
s.frame_set(820)
root=s.objects['Mothership'].parent
plan=json.loads((D.parent/'R3-roster.json').read_text(encoding='utf8'))
new=plan['vacant'].copy()
for d,k,other in [(1,'22','23'),(-1,'23','22')]:
 new[k]=dict(localXYZ=[600*d,1380,40],offsetKm=[3000*d,6900,200],pair='11',opposite=other)
with b.data.libraries.load(str(D/'Triad-R5.blend'),link=False) as (src,dst):
 dst.collections=[n for n in src.collections if n[:2] in new]
assert len(dst.collections)==6
def save(n,x):
 (D/n).write_text(json.dumps(x,indent=2,ensure_ascii=False),encoding='utf8')
fleet=b.data.collections.new('R5   /   攻击舰');s.collection.children.link(fleet)
for col in dst.collections:
 fleet.children.link(col)
b.context.view_layer.update()
for col in dst.collections:
 k=col.name[:2];order=new[k]
 parent=next(o for o in col.objects if o.type=='EMPTY')
 objs=[o for o in col.objects if o.type=='MESH']
 for o in b.context.selected_objects:o.select_set(False)
 for o in objs:
  o.parent=None;o.matrix_world=Matrix.Identity(4);o.select_set(True)
 b.context.view_layer.objects.active=objs[0];b.context.view_layer.update()
 assert len(b.context.selected_objects)==len(objs)
 b.ops.object.join()
 o=objs[0];o.name='Attack.'+k;o.data.name=o.name
 o.parent=root;o.matrix_parent_inverse=Matrix.Identity(4);o.location=order['localXYZ']
 for key in parent.keys():o[key]=parent[key]
 o['编队对位']=order['pair'];o['对舰编号']=order['opposite'];o['编队']='三体舰队'
 o['舰名']='三体舰队 · '+k+' '+o['舰级']+'级攻击舰'
 b.data.objects.remove(parent,do_unlink=True)
 plan['active'][k]=dict(object=o.name,role='攻击舰',opposite=order['opposite'],pair=order['pair'],offsetKm=order['offsetKm'],design=o['舰级'])
 o.select_set(False)
newly_joined=[s.objects['Attack.'+k] for k in new]
for col in dst.collections:
 ob=col.objects[0]
 fleet.objects.link(ob)
 b.data.collections.remove(col)
duplicates={}
for o in newly_joined:
 base=o.data
 o.data=base.copy()
 if not base.users:b.data.meshes.remove(base)
 o.data.name=o.name
 for j,m in enumerate(o.data.materials):
  if m not in duplicates:duplicates[m]=m.copy()
  o.data.materials[j]=duplicates[m]
for mesh in list(b.data.meshes):
 if not mesh.users and mesh.library_weak_reference:b.data.meshes.remove(mesh)
for m,local in duplicates.items():
 name=m.name
 if not m.users:b.data.materials.remove(m)
 local.name=name
for mat in b.data.materials:
 if mat.name.startswith('TRI   /'):
  for n in mat.node_tree.nodes:
   if n.type=='AMBIENT_OCCLUSION':n.inputs['Distance'].default_value*=5000.
   if n.type=='BUMP':n.inputs['Distance'].default_value*=5000.
plan['active']=dict(sorted(plan['active'].items()));plan['count']=23;plan['vacant']={}
save('R5-roster.json',plan)
save('positions-R5.json',[[r['object'],*r['offsetKm']] for r in plan['active'].values()])
s['修订']='R5 · 双港级朝向校正及舰体精修'
s['修订说明']='01 号母舰居中，06、07 号侦察舰领航，烬脊、双港、垂翼各一对，合计 23 艘。'
s['预留舰位']='{}';s['在编数量']=23
s['审核机位']='R3 Stern / R3 Bow / R3 Angle'
s.frame_set(820);b.context.view_layer.update()
for lib in list(b.data.libraries):
 if Path(b.path.abspath(lib.filepath)).name=='Triad-R5.blend' and not lib.users_id:
  b.data.libraries.remove(lib)
print('Paths',len(b.utils.blend_paths()),'camera',s.camera.name,flush=True)
for a in (b.data.objects,b.data.collections,b.data.meshes,b.data.materials):
 print([ob.name for ob in a if ob.library_weak_reference][:7])
assert not b.utils.blend_paths() and s.camera.name=='Dolly'
b.ops.wm.save_as_mainfile(filepath=str(D/'Keel-R5.blend'),copy=True,compress=True)
print('Saved R5',flush=True)
