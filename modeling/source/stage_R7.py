from pathlib import Path
import bpy as b,numpy as np, json,itertools
from mathutils import Vector as V,Matrix
s=b.context.scene;s.frame_set(820);O=b.data.objects
roster=json.loads(Path('Triad-R5/R5-roster.json').read_text(encoding='utf8'))['active']
mount=O['Mothership'].parent
S=5000
sources=["Triad-R6/Keel-R6","Mother01/Mothership-01-Arc","Vigil09/Pass18/Vigil-24-Pass18","Relay08/Pulse/Keel-R4-Pulse"]
def append(idx,root,tag,group):
 src=json.loads(Path('R7-'+Path(sources[idx]).name+'.json').read_text(encoding='utf8'))
 rows=[o for o in src['objects'] if o[0]==root or o[2]==root and o[1]!='CAMERA']
 assert not any(q[6] for q in rows if q[0]!=root)
 with b.data.libraries.load(str(Path(sources[idx]+'.blend').resolve()),link=False) as (fr,to):
  to.objects=[q[0] for q in rows]
 top=b.data.collections.new(group);s.collection.children.link(top)
 local={}
 for o,q in zip(to.objects,rows):
  assert o and (o.type!='MESH' or len(o.data.polygons)==q[10])
  gn=q[9][0]
  if gn not in local:
   g=b.data.collections.new(gn.replace('08  ∙','25  ∙'));top.children.link(g);local[gn]=g
  local[gn].objects.link(o)
  if q[0]==root:r=o
  if o.type=='FONT' and tag=='25' and o.data.body.strip().startswith('08'):
   o.data.body=o.data.body.replace('08','25');o.name=o.name.replace('08','25')
  if o.type=='LIGHT' and idx!=3 and o.data.type!='SUN':
   d=o.data;d.energy*=S*S
   if d.type=='AREA':
    d.size*=S
    if d.shape in ['RECTANGLE','ELLIPSE']:d.size_y*=S
   else:d.shadow_soft_size*=S
   if d.use_custom_distance:d.cutoff_distance*=S
 if idx==2:
  hub=r;r=next(o for o in to.objects if o.name.startswith('01   /   深龙骨'))
  for k in hub.keys():r[k]=hub[k]
  for o in to.objects:
   if o not in (r,hub):o.parent=r
  hub.parent=None
 if idx!=3:
  mats={m for o in to.objects if o and o.type=='MESH' for m in o.data.materials if m and m.node_tree}
  for m in mats:
   for n in m.node_tree.nodes:
    if n.type in ['PRINCIPLED_VOLUME','VOLUME_SCATTER','VOLUME_ABSORPTION']:
     for inp in ('Density','Emission Strength'):
      if inp not in n.inputs:continue
      dest=n.inputs[inp]
      if not dest.is_linked:dest.default_value/=S
      else:
       tree=m.node_tree;a=tree.nodes.new('ShaderNodeMath');a.operation='MULTIPLY';a.inputs[1].default_value=1/S;a.location=n.location-V((200,90));tree.links.new(dest.links[0].from_socket,a.inputs[0]);tree.links.new(a.outputs[0],dest)
 if idx==2:O.remove(hub,do_unlink=True)
 r.parent=mount;r.matrix_parent_inverse=Matrix.Identity(4);r['舰号']=tag
 return r
old=O['Mothership'];old.name='R6 hull'
m=append(1,'Mothership','01','01 · 弧光 · 舰体与机库')
for o in s.objects:
 for c in o.constraints:
  if hasattr(c,'target') and c.target==old:c.target=m
 if o.type=='CAMERA' and o.data.dof.focus_object==old:o.data.dof.focus_object=m
O.remove(old,do_unlink=True);m.name='Mothership';m.location=(0,0,0)
v=append(2,'Vigil  •  24  /  望舒','24','24 · 望舒 · 舰桥改型')
w=append(3,'Relay','25','25 · 白鹭 · 星间脉冲')
for o,num,code,name,role,other,x in [(v,'24','Vigil.24','望舒','战略舰','25',625),(w,'25','Relay.25','白鹭','通讯舰','24',-625)]:
 o.name=code;o.location=(x,530,10);o['舰名']=name;o['舰种']=role;o['编队对位']='12';o['对舰编号']=other;o['对舰状态']='异型配对'
 roster[num]=dict(object=code,role=role,design=name,opposite=other,pair='12',offsetKm=[int(t*5) for t in o.location])
w['原舰号']='08'
s['修订']='R7 · 联合编队';s['在编数量']=25;s['预留舰位']='{}';s['修订说明']='01 弧光 / 六艘 R6 / 24 望舒 P18 / 25 白鹭（原 08）'
b.context.view_layer.update()
for lib in list(b.data.libraries):
 print('lib',lib.name,lib.users,flush=True)
 if lib.users==0:b.data.libraries.remove(lib)
print('Paths',b.utils.blend_paths(),flush=True)
assert not any(o.library for o in s.objects)
def points(r):
 out=[]
 for obj in [r]+list(r.children_recursive):
  if obj.type!='MESH' or obj.hide_render:continue
  a=np.empty(len(obj.data.vertices)*3,'f');obj.data.vertices.foreach_get('co',a)
  out.append(a.reshape((-1,3))@np.array(obj.matrix_world.to_3x3(),dtype='f').T/S+np.array(obj.matrix_world.translation-r.matrix_world.translation,'f')/S)
 return np.concatenate(out)
allpts={}
for k,j in roster.items():
 o=O[j['object']];p=points(o)
 assert o.parent==mount and o['舰号']==k
 print(k,len(p),p.min(0).round(1),p.max(0).round(1),flush=True)
 allpts[k]=p
np.savez('R7-points.npz',**allpts)
Path('R7-roster-pre.json').write_text(json.dumps(roster,ensure_ascii=False),encoding='utf8')
b.ops.wm.save_as_mainfile(filepath=str(Path('R7-stage.blend').resolve()),compress=True,copy=True)
