import bpy as b,json,math,numpy as np,itertools
from pathlib import Path
from mathutils import Vector,Matrix
from math import radians
s=b.context.scene;s.frame_set(820);O=b.data.objects
roster=json.loads(Path('R7-roster.json').read_text(encoding='utf8'))['active']
centre=O['Mothership'].matrix_world.translation.copy();S=5000.
def sister(base,num,title):
 old=O[roster[base]['object']]
 bank=b.data.collections.new(num+' · '+title);s.collection.children.link(bank)
 groups={};parts={}
 for obj in [old]+list(old.children):
  ob=obj.copy();parts[obj]=ob
  if obj.data:ob.data=obj.data.copy()
  ob.name=num+' / '+obj.name
  tag=obj.users_collection[0].name
  if tag not in groups:
   group=b.data.collections.new(num+' / '+tag[2:].strip());bank.children.link(group);groups[tag]=group
  groups[tag].objects.link(ob)
  if ob.type=='FONT' and ob.data.body.startswith(base):
   ob.data.body=ob.data.body.replace(base,num);ob.name=ob.name.replace(base,num)
  if ob.type=='MESH' and num=='27' and obj.name.startswith('光路'):
   attr=ob.data.attributes['Uplink'].data;v=np.empty(len(attr),'f');attr.foreach_get('value',v);attr.foreach_set('value',v+.31)
 main=parts[old]
 for orig,ob in parts.items():
  if orig!=old:ob.parent=main
  if ob.type=='LIGHT' and num=='26' and ob.location.x<0:ob.data.energy*=.83
 main.name=old.name.replace(base,num);main['舰号']=num;main['对舰编号']=base;old['对舰编号']=num
 roster[num]=dict(roster[base],object=main.name,opposite=base)
 for a in (old,main):
  a['对舰状态']='同型配对';a['编队对位']='12' if base=='24' else '13'
 for code in (base,num):roster[code]['pair']=old['编队对位']
 return main
sister('24','26','望舒');sister('25','27','白鹭')
# Locally adjust blue/amber highlights and activation timing for the new hulls.
newm={}
for k in ['24','26']:
 o=O[roster[k]['object']];o.scale=(3,3,3);o['相对原型倍率']=3.
 for a in [o]+list(o.children):
  if a.type=='LIGHT':
   d=a.data;d.energy*=9
   if d.type=='AREA':
    d.size*=3
    if d.shape in ['RECTANGLE','ELLIPSE']:d.size_y*=3
   elif d.type!='SUN':d.shadow_soft_size*=3
   if d.use_custom_distance:d.cutoff_distance*=3
  if a.type!='MESH':continue
  for i,m in enumerate(a.data.materials):
   if not m or not m.node_tree:continue
   if k=='26' and '琥珀标线' in m.name:
    if m not in newm:
     fresh=m.copy();fresh.name='26 / 浅金标线';newm[m]=fresh
     for n in fresh.node_tree.nodes:
      if n.type=='BSDF_PRINCIPLED':
       c=n.inputs['Base Color']
       if c.is_linked:
        t=fresh.node_tree;mix=t.nodes.new('ShaderNodeMixRGB');mix.inputs[0].default_value=.38;mix.inputs[2].default_value=(.52,.32,.095,1);t.links.new(c.links[0].from_socket,mix.inputs[1]);t.links.new(mix.outputs[0],c)
       else:c.default_value=(.56,.33,.11,1)
    a.data.materials[i]=newm[m]
   if any(n.type in ['PRINCIPLED_VOLUME','VOLUME_SCATTER','VOLUME_ABSORPTION'] for n in m.node_tree.nodes):
    key=(m,k)
    if key not in newm:
     fresh=m.copy();fresh.name=k+' / '+m.name;newm[key]=fresh;t=fresh.node_tree
     for n in list(t.nodes):
      if n.type not in ['PRINCIPLED_VOLUME','VOLUME_SCATTER','VOLUME_ABSORPTION']:continue
      for name in ['Density','Emission Strength']:
       if name not in n.inputs:continue
       inp=n.inputs[name]
       if inp.is_linked:
        mul=t.nodes.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=(.31 if k=='26' and name=='Emission Strength' else 1/3)
        t.links.new(inp.links[0].from_socket,mul.inputs[0]);t.links.new(mul.outputs[0],inp)
       else:inp.default_value/=3
    a.data.materials[i]=newm[key]
xyz={}
roster['24']['opposite']='26';roster['25']['opposite']='27'
def pair(k,x,y,z):
 xyz[k]=[x,y,z];xyz[roster[k]['opposite']]=[-x,y,z]
pair('24',1300,715,-80)
pair('25',-670,540,70)
pair('20',2190,500,0)
pair('02',1850,1080,55);pair('05',655,1200,55)
pair('03',640,-180,-55);pair('11',1850,-80,-55)
pair('06',460,2150,165)
pair('15',1010,2030,165);pair('08',1660,1850,165)
pair('22',740,1710,95)
pair('09',450,-1070,-150);pair('10',910,-890,-150)

roster['24']['opposite']='26';roster['25']['opposite']='27'
for k,p in xyz.items():
 o=O[roster[k]['object']];o.location=p;roster[k]['offsetKm']=[int(t*5) for t in p]
for k in ['24','26']:roster[k]['scaleFromR7']=3
roster=dict(sorted(roster.items()))
ships=[O[v['object']] for v in roster.values()]
s['修订']='R8 · 双望舒与双白鹭';s['在编数量']=27;s['修订说明']='母舰居中，24 与 26 为两翼战略舰，25 与 27 为内侧通讯舰。'
s.frame_set(820);b.context.view_layer.update()
assert len(xyz)==26
Path('R8-roster.json').write_text(json.dumps(dict(count=27,active=roster,vacant={}),ensure_ascii=False,indent=2),encoding='utf8')
cache=np.load('R7-points.npz')
shippts=[cache[{'26':'24','27':'25'}.get(k,k)]*(3 if k in ('24','26') else 1)+np.array(o.location) for k,o in zip(roster,ships)]
from bpy_extras.object_utils import world_to_camera_view
from math import radians,cos,sin

assert not b.utils.blend_paths()
basecam=s.camera
original_blur=s.render.use_motion_blur
def configure():
 p=b.context.preferences.addons['cycles'].preferences
 try:
  p.compute_device_type='CUDA'
  devices=p.get_devices_for_type('CUDA')
  for device in devices:device.use=device.type=='CUDA'
  if any(device.type=='CUDA' for device in devices):s.cycles.device='GPU'
 except Exception as err:print(str(err))
 s.render.use_persistent_data=True
 s.render.use_motion_blur=False;s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
 s.cycles.samples=36;s.cycles.use_denoising=True;s.cycles.adaptive_threshold=.025;s.cycles.adaptive_min_samples=10
 s.render.image_settings.file_format='PNG'
shots=[]

boxes=[(p.min(0),p.max(0)) for p in shippts]
for (a,h),(c,d) in itertools.combinations(boxes,2):
 assert np.maximum(a-d,c-h).max()>20
positions=[[o.name,*[round(v*5) for v in o.location]] for o in ships]
Path('positions-R8.json').write_text(json.dumps(positions))
target=Vector((0,440,0))
for name,az,el,rr,r in [('Stern',-90,34,0,8000),('Bow',90,47,0,8000),('Angle',-64,40,0,8000)]:
 cam=b.data.cameras.new('R8 '+name);ob=O.new('R8 '+name,cam)
 s.collection.objects.link(ob);cam.clip_start=1000;cam.clip_end=2.2e8
 cam.sensor_width=36;cam.sensor_fit='HORIZONTAL';cam.dof.use_dof=False;ob.rotation_mode='QUATERNION'
 a,e,t=map(radians,(az,el,rr))
 d=Vector((cos(a)*cos(e),sin(a)*cos(e),sin(e)));x=Vector((-sin(a),cos(a),0));y=d.cross(x)
 U=x*cos(t)+y*sin(t);V=-x*sin(t)+y*cos(t)
 ob.rotation_quaternion=Matrix([U,V,d]).transposed().to_quaternion()
 ob.location=centre+(target+d*r)*S
 b.context.view_layer.update()
 rel=[(q-np.array((ob.location-centre)/S))@np.array(ob.rotation_quaternion.to_matrix()) for q in shippts]
 assert max(z[:,2].max() for z in rel)<0
 points=[-z[:,:2]/z[:,2:] for z in rel]
 p=np.concatenate(points)
 low=p.min(0);high=p.max(0);off=(low+high)*.5
 if name!='Angle':off[0]=0.
 scale=min(np.array([1670,910])/(high-low))
 cam.lens=scale*36/1920;cam.shift_x=off[0]*scale/1920;cam.shift_y=off[1]*scale/1920
 b.context.view_layer.update()
 info={'file':'R8-Fleet-'+name+'.png','frame':820,'lens':cam.lens,'shift':[cam.shift_x,cam.shift_y],'position':list(ob.location),'rotation':list(ob.rotation_quaternion),'fleet':[]}
 dirs=np.stack([np.cos(np.arange(48)*np.pi/48),np.sin(np.arange(48)*np.pi/48)])
 extrema=[]
 for idx,q in enumerate(points):
  pix=(q-off)*np.array([scale,-scale])+[960,540]
  lo=pix.min(0);hi=pix.max(0)
  assert np.all(lo>[45,51]) and np.all(hi<[1875,1029]),(idx,lo,hi)
  world=centre+Vector(shippts[idx][0])*S
  pt=world_to_camera_view(s,ob,world)
  assert np.linalg.norm(np.array([pt.x*1920,(1-pt.y)*1080])-pix[0])<.1
  bounds=np.stack((lo,hi)).round(2).tolist()
  info['fleet'].append({'id':'%02d'%(idx+1),'name':ships[idx].name,'bbox':bounds})
  a0=[];a1=[]
  for batch in np.array_split(pix,max(1,len(pix)//6000)):
   u=batch@dirs;a0.append(u.min(0));a1.append(u.max(0))
  extrema.append([np.min(a0,0),np.max(a1,0)])
 gaps=sorted((float(np.maximum(aa-dd,cc-bb).max()),i+1,j+1) for i,(aa,bb) in enumerate(extrema) for j,(cc,dd) in enumerate(extrema) if j>i)
 print('FLEET',name,'smallest gaps',gaps[:6],flush=True)
 info['nearest']=gaps[:6]
 Path(info['file'].replace('.png','.json')).write_text(json.dumps(info,indent=2))

 assert gaps[0][0]>5
 shots.append((ob,info))
s.camera=basecam
for scr in b.data.screens:
 for a in scr.areas:
  if a.type=='VIEW_3D':
   view=a.spaces.active;view.use_local_camera=True;view.camera=shots[0][0];view.region_3d.view_perspective='CAMERA';view.overlay.show_overlays=False
s['审核机位']='R8 Stern / R8 Bow / R8 Angle'
assert not Path('Keel-R8.blend').exists()
b.ops.wm.save_as_mainfile(filepath=str(Path('Keel-R8.blend').resolve()),copy=True,compress=True)
configure()
for ob,info in shots:
 s.camera=ob
 s.render.filepath=str(Path(info['file']).resolve())
 if not Path(info['file']).exists():'model-only' not in __import__('sys').argv and b.ops.render.render(write_still=True)
 print('DONE',info['file'],flush=True)
