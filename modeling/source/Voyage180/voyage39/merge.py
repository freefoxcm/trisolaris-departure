"""B39 editable Cycles asset. Migrate B36-38 into the 01 ship only."""
import bpy as b,bmesh,numpy as np,json,os,sys,time,hashlib
from pathlib import Path
from mathutils import Vector,Matrix
d=Path(__file__).resolve().parent
proj=d.parents[1]
source=proj/'Departure-R11'
base=source/'Keel-R11.blend'
assert b.data.filepath and Path(b.data.filepath).resolve()==base
s=b.context.scene
orig=s.frame_current
s.frame_set(1)
O=b.data.objects;root=O['Mothership'];lamp=O['01 / 1 · 舷缘识别灯'];shoulder=O['右舷  /  弧翼 · 整体肩缘 1']
original=set([root,*root.children_recursive])
assert len(original)==318 and len(lamp.data.loop_triangles)==140
assert all(np.allclose(np.array(obj.matrix_world),np.eye(4)) for obj in (root,lamp,shoulder))
assert not any(x.name.startswith('B39') for x in b.data.materials)
def state():
 return {ob.name:[ob.type,ob.data.name if ob.data else '',list(m.name if m else '-' for m in ob.data.materials) if ob.type in ('MESH','FONT') else [],ob.parent.name if ob.parent else '',len(ob.data.polygons) if ob.type=='MESH' else 0] for ob in s.objects if ob not in original and ob not in root.children_recursive}
before=state()
(d/'unaffected.json').write_text(json.dumps(before,ensure_ascii=False),encoding='utf8')
pal,cams=json.loads((d/'recipe.json').read_text(encoding='utf8'))
# Exclude the dust volume in the hangar, shared effects and emitters.
pal={k:v for k,v in pal.items() if '微尘' not in k}
M=np.load(d.parent/'voyage37/optics.npy')
assert len(M)==115464
images={}
for k in ('Armor-Color','Armor-RMH','Deck-Color','Deck-RMH','Jade-Color','Ice-Color'):
 im=b.data.images.load(str(d/(k+'.png')))
 im.name='B39 · '+k
 im.colorspace_settings.name='Non-Color'
 im.pack()
 im.filepath='//B39_Textures/'+k+'.png'
 assert im.packed_file
 images[k]=im
def node(t,kind,x,y,label=''):
 n=t.nodes.new('ShaderNode'+kind);n.location=(x,y)
 if label:n.label=label
 return n
def link(t,n,o,m,i):
 t.links.new(n.outputs[o],m.inputs[i])
def mat(name,col,metal,rough):
 m=b.data.materials.new('B39 · '+name)
 m.use_nodes=True;m.diffuse_color=(*col,1);m.metallic=metal;m.roughness=rough
 t=m.node_tree;t.nodes.clear()
 bs=node(t,'BsdfPrincipled',280,290,'表面 / Cycles');bs.width=250
 for k,val in [('Base Color',(*col,1)),('Metallic',metal),('Roughness',rough)]:bs.inputs[k].default_value=val
 out=node(t,'OutputMaterial',620,290);link(t,bs,0,out,0)
 return m,t,bs
def img(t,k,uv,x,y):
 n=node(t,'TexImage',x,y,k)
 n.image=images[k];n.extension='EXTEND'
 link(t,uv,0,n,0)
 return n
def coating(k,col,deck=False):
 m,t,bs=mat(k,col,.76 if deck else .37,.39)
 layer='B39_Surface';prefix='Deck' if deck else 'Armor'
 uv=node(t,'UVMap',-1110,240);uv.uv_map=layer
 al=img(t,prefix+'-Color',uv,-850,360)
 rm=img(t,prefix+'-RMH',uv,-850,-15)
 split=node(t,'SeparateColor',-490,-30,'R 粗糙度    G 金属度    B 高度')
 link(t,rm,0,split,0)
 mul=node(t,'VectorMath',-112,360,'底色与涂层');mul.operation='MULTIPLY'
 mul.inputs[1].default_value=(1.,1.,1.) if deck else tuple(v/.61 for v in col)
 link(t,al,0,mul,0);link(t,mul,0,bs,'Base Color')
 link(t,split,0,bs,'Roughness');link(t,split,1,bs,'Metallic')
 bump=node(t,'Bump',-90,-177,'接缝与拉丝纹理')
 bump.inputs['Strength'].default_value=.53 if deck else .42
 bump.inputs['Distance'].default_value=.018 if deck else .23
 link(t,split,2,bump,'Height');link(t,bump,0,bs,'Normal')
 bs.inputs['Anisotropic'].default_value=.35 if deck else .18
 tangent=node(t,'Tangent',-81,-440,'板材纹理方向');tangent.direction_type='UV_MAP';tangent.uv_map=layer
 link(t,tangent,0,bs,'Tangent')
 return m
def alloy(name,col,met,rough):
 m,t,bs=mat(name,col,met,rough)
 tc=node(t,'TexCoord',-1140,280);tc.object=root
 scale=node(t,'VectorMath',-925,240,'磨砂方向');scale.operation='MULTIPLY'
 scale.inputs[1].default_value=(8,63,47)
 tex=node(t,'TexNoise',-674,270,'金属细纹');tex.inputs['Scale'].default_value=1.8;tex.inputs['Detail'].default_value=2.
 link(t,tc,'Object',scale,0);link(t,scale,0,tex,0)
 mp=node(t,'MapRange',-215,230,'反光分布')
 mp.inputs['To Min'].default_value=rough-.127;mp.inputs['To Max'].default_value=rough+.127
 link(t,tex,0,mp,0);link(t,mp,0,bs,'Roughness')
 bump=node(t,'Bump',-227,-90,'加工纹理');bump.inputs['Distance'].default_value=.0012;bump.inputs['Strength'].default_value=.16
 link(t,tex,0,bump,'Height');link(t,bump,0,bs,'Normal')
 if met>.45:bs.inputs['Anisotropic'].default_value=.31
 return m
def optic(name,key,col,energy):
 m,t,bs=mat(name,col,.15,.172)
 bs.inputs['Coat Weight'].default_value=.84;bs.inputs['Coat Roughness'].default_value=.085
 bs.inputs['IOR'].default_value=1.48
 if key:
  uv=node(t,'UVMap',-1080,310);uv.uv_map='B39_Surface'
  tex=img(t,key+'-Color',uv,-830,305)
  link(t,tex,0,bs,'Emission Color')
  geom=node(t,'NewGeometry',-800,-78);dot=node(t,'VectorMath',-518,-68,'光学罩朝向')
  dot.operation='DOT_PRODUCT';dot.inputs[1].default_value=(-.109821,-.01903,.993769)
  link(t,geom,'Normal',dot,0)
  ramp=node(t,'MapRange',-248,33,'侧缘衰减')
  ramp.inputs['To Min'].default_value=energy*.108;ramp.inputs['To Max'].default_value=energy
  link(t,dot,'Value',ramp,0);link(t,ramp,0,bs,'Emission Strength')
 else:
  bs.inputs['Emission Color'].default_value=(1.,.215,.026,1)
  bs.inputs['Emission Strength'].default_value=energy
 return m
def arr(seq,k,n,dtype='f'):
 a=np.empty((len(seq),n),dtype);seq.foreach_get(k,a.ravel());return a
def uvmap(mesh,coord):
 u=mesh.uv_layers.get('B39_Surface') or mesh.uv_layers.new(name='B39_Surface',do_init=False)
 u.uv.foreach_set('vector',np.ascontiguousarray(coord,'f').ravel())
 mesh.update()
def uv_armor(ob):
 mesh=ob.data
 v=arr(mesh.vertices,'co',3)
 mat=np.asarray(root.matrix_world.inverted()@ob.matrix_world,dtype='f')
 pos=v@mat[:3,:3].T+mat[:3,3]
 ix=arr(mesh.loops,'vertex_index',1,'i').ravel()
 co=pos[ix]
 n=arr(mesh.polygons,'normal',3)@np.linalg.inv(mat[:3,:3])
 count=arr(mesh.polygons,'loop_total',1,'i').ravel()
 norm=np.repeat(n,count,axis=0)
 top=(norm[:,2]>.61)&(co[:,2]>20.)
 uv=np.column_stack([(co[:,1]+224)/1344,.75+(co[:,2]+320)/2560])
 face=np.abs(norm[:,1])>np.abs(norm[:,0])
 uv[face,0]=(co[face,0]+672)/1344
 bottom=(norm[:,2]<-.61)|(np.abs(norm[:,2])>.61)&~top
 uv[bottom,1]=.75+(co[bottom,0]+448)/3584
 uv[top]=(co[top,:2]+[448.,224.])/[896.,1792.]
 uvmap(mesh,uv)
layers={}
changed=[]
seen=set()
for ob in [root,*root.children_recursive]:
 if ob.type!='MESH' or ob==lamp or ob.hide_render:continue
 mesh=ob.data
 if mesh in seen:continue
 relevant=[(i,m.name) for i,m in enumerate(mesh.materials) if m and m.name in pal]
 if not relevant:continue
 if mesh.users>1 and any(z not in original and z.type=='MESH' and z.data==mesh for z in O):
  ob.data=mesh=mesh.copy()
 seen.add(mesh)
 for i,k in relevant:
  if k not in layers:layers[k]=coating('装甲 / '+k,pal[k])
  mesh.materials[i]=layers[k]
 uv_armor(ob);changed.append(ob.name)
print('MATERIALS',len(layers),'MESHES',len(changed),flush=True)
# Stitch the 64 longitudinal subdivisions into the same shoulder, sharing original boundaries.
mesh=shoulder.data
assert len(mesh.loop_triangles)==4052
tri=mesh.loop_triangles
ids=np.array([6+i*16 for i in range(21)])
faces=[tri[int(i)].polygon_index for i in ids]
assert all(tri[int(i+1)].polygon_index==k for i,k in zip(ids,faces)) and len(set(faces))==21
mesh.materials.append(coating('右舷 / 拉丝甲板',(.158,.187,.211),True))
slot=len(mesh.materials)-1
bm=bmesh.new();bm.from_mesh(mesh);bm.faces.ensure_lookup_table()
edges=set()
for k in faces:
 f=bm.faces[k];f.material_index=slot;f.smooth=True
 for e in f.edges:
  if e.calc_length()>50:edges.add(e)
assert len(edges)==22,len(edges)
bmesh.ops.subdivide_edges(bm,edges=list(edges),cuts=63,use_grid_fill=True,smooth=0.,use_only_quads=False)
bm.normal_update();bm.to_mesh(mesh);bm.free();mesh.update()
mask=arr(mesh.polygons,'material_index',1,'i').ravel()==slot
print('DECK',sum(mask),len(mesh.polygons),flush=True)
assert sum(mask)==1344
uv_armor(shoulder)
u=mesh.uv_layers['B39_Surface'];coord=arr(u.uv,'vector',2)
ix=arr(mesh.loops,'vertex_index',1,'i').ravel()
verts=arr(mesh.vertices,'co',3)[ix]
loops=np.repeat(mask,arr(mesh.polygons,'loop_total',1,'i').ravel())
coord[loops]=(verts[loops,:2]-[294.,155.])/[112.,72.]
uvmap(mesh,coord)
# Validate the replacement patch against all of B36's re-tessellated vertices.
A=np.unique(verts[loops].round(3),axis=0)
B=np.unique(M[M[:,0,9]==28,:,:3].reshape(-1,3).round(3),axis=0)
assert len(A)==len(B)==1430
def sortgrid(a):return a[np.lexsort((a[:,0],a[:,1].round(1)))]
err=abs(sortgrid(A)-sortgrid(B)).max()
print('GRID',err,flush=True)
assert err<.01

# Re-use the original beacon object so its naming, parenting and references survive.
facets=M[:,:,9][:,0]
materials={}
def makepart(label,data,old=None):
 raw=data.reshape(-1,10)
 pts,ids=np.unique(raw[:,:3],axis=0,return_inverse=True)
 ids=ids.reshape(-1,3)
 mesh=b.data.meshes.new('B39 / '+label)
 mesh.from_pydata(pts.tolist(),[],ids.tolist())
 mesh.update()
 n=len(mesh.polygons)
 assert n==len(data) and not mesh.validate(verbose=False)
 if old is not None:
  old.modifiers.clear();old.data=mesh
  ob=old
 else:
  ob=O.new('B39 · '+label,mesh)
  lamp.users_collection[0].objects.link(ob);ob.parent=root
 values,j=np.unique(data[:,0,6:],axis=0,return_inverse=True)
 nb=[]
 for rgba in values:
  col=tuple(float(v) for v in rgba[:3]);code=int(rgba[3])
  if (code,col) not in materials:
   if code==24:ma=optic('舷灯 / 翡翠光学罩','Jade',(.013,.175,.08),5.8)
   elif code==25:ma=optic('舷灯 / 冰白光学罩','Ice',(.08,.19,.27),6.5)
   elif code==29:ma=optic('舷灯 / 琥珀指示器',None,(.32,.078,.018),3.1)
   else:
    name,metal,rough={21:('珐琅与漆面',.56,.36),22:('加工合金',.93,.29),23:('绝缘密封圈',.025,.74),26:('阳极氧化铜',.89,.29),27:('螺栓钢',.945,.236)}[code]
    ma=alloy(name+' '+('%02d'%len(materials)),col,metal,rough)
   materials[code,col]=ma
  mesh.materials.append(materials[code,col])
 mesh.polygons.foreach_set('material_index',np.ascontiguousarray(j,'i').ravel())
 for code in [24,25]:
  if code not in values[:,3]:continue
  p=raw[:,:3]-[390.,192.45,101.96668]
  xy=p@np.array([[.99394914,-.00209035],[0.,.9998189],[.10984132,.01891553]])
  uvmap(mesh,(xy-[0.,1.12 if code==24 else -1.42])/([2.01,2.68] if code==24 else [2.02,.922])+.5)
  mesh.polygons.foreach_set('use_smooth',np.ones(n,dtype='?'))
  mesh.normals_split_custom_set(raw[:,3:6].tolist())
 ob['B39']=label
 print('PART',label,len(mesh.polygons),flush=True)
 return ob
lp=M[:28224]
makepart('右舷导航灯 · 底座与防护架',lp[~np.isin(lp[:,0,9],[24,25,29])],lamp)
for c,title in [(24,'航灯 / 绿色光学罩'),(25,'航灯 / 冷白光学罩'),(29,'航灯 / 琥珀光条')]:
 makepart(title,lp[lp[:,0,9]==c])
makepart('右舷甲板 / 线槽、散热格栅与检修盖',M[28224+2688:])
root['B39']='右舷灯组和甲板已实装 · B38 涂层与磨损 · Blender Cycles'
root['B39_coating_slots']=len(layers)
root['B39_grid_error_m']=float(err)
root['B39_count']=len(root.children_recursive)
assert before==state()
s.frame_set(orig)
s['B39']='01 / 晨界 · 舰体总成'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(source/'Keel-R11.B39-stage.blend'),compress=True,relative_remap=False)
print('MASTER STAGED',flush=True)
