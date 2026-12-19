from pathlib import Path
import bpy as b,numpy as np,json,hashlib,collections
D=Path(__file__).resolve().parent
s=b.context.scene;s.frame_set(1)
r=json.loads(Path('R10-roster.json').read_text(encoding='utf8'))['active']
dawn=Path(b.data.filepath).stem=='Dawn'
names=['Mothership'] if dawn else [o['object'] for o in r.values()]
details={}
for name in names:
 root=s.objects[name];P=[];slots={};faces=0;lights=[];components=[];fprint=hashlib.sha256()
 for ob in [root]+list(root.children_recursive):
  if ob.type=='LIGHT':lights.append([ob.name,*ob.location,ob.data.energy]);continue
  if ob.type!='MESH':continue
  me=ob.data;a=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',a)
  mat=np.empty(len(me.polygons),'i');me.polygons.foreach_get('material_index',mat)
  fprint.update(a.tobytes());faces+=len(mat);components.append(ob.name)
  p=a.reshape(-1,3)@np.array(ob.matrix_world.to_3x3()).T+np.array(ob.matrix_world.translation-root.matrix_world.translation)
  P.append(p/(1 if dawn else 5000))
  for j,n in enumerate(np.bincount(mat)):
   if n and j<len(me.materials) and me.materials[j]:
    ma=me.materials[j];slots[ma.name]=slots.get(ma.name,0)+int(n)
 p=np.concatenate(P)
 details[name]=dict(geo=fprint.hexdigest(),meshes=components,faces=faces,mats=slots,lights=lights,lo=p.min(0).tolist(),hi=p.max(0).tolist(),rot=list(root.rotation_euler),scale=list(root.scale))
if dawn:
 print('Extra parents',[(o.name,o.parent.name) for o in s.objects if o.parent and o.parent!=s.objects['Mothership']][:20])
data=dict(detail=details,scene=list(s.keys()),cam=s.camera.name,collection=[[g.name,len(g.objects)] for g in b.data.collections],top=[(o.name,o.type,list(o.location),list(o.dimensions),o.data.energy if o.type=='LIGHT' else None, bool(o.animation_data)) for o in s.objects if not o.parent and o.type!='CAMERA'],motion=[a.name for a in b.data.actions],world=s.world.name,look=s.view_settings.look,exp=s.view_settings.exposure,composite=[n.type for n in s.compositing_node_group.nodes] if s.compositing_node_group else [])
(D/('dawn.json' if dawn else 'ship.json')).write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')
