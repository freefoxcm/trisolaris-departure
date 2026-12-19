import bpy as b, math, json, sys, random, numpy as np
from pathlib import Path
from math import pi,cos,sin,tau
from mathutils import Vector as V,Matrix
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from cameras import roster,origin,cuts
s=b.context.scene;s.frame_set(820);O=s.objects
R=int(sys.argv[-1])
pads=json.loads((D/'pads.json').read_text(encoding='utf8'))
def setting(key,val):
 s[key]=val;s.id_properties_ui(key).update(min=0.,max=5.,default=val)
setting('舷侧流光',1.);setting('等离子羽流',1.);setting('识别灯',1.)
class Graph:
 def __init__(self,name):
  self.mat=b.data.materials.new(name);self.mat.use_nodes=True
  self.nt=self.mat.node_tree;self.nt.nodes.clear();self.out=self.node('OutputMaterial')
 def link(self,dst,x):
  if hasattr(x,'node'):self.nt.links.new(x,dst)
  else:dst.default_value=x
 def node(self,type,*args):
  n=self.nt.nodes.new('ShaderNode'+type)
  for i,x in enumerate(args):
   if x is not None:self.link(n.inputs[i],x)
  return n
 def value(self,key,form):
  n=self.node('Value');n.label=key;n.name=key
  drv=n.outputs[0].driver_add('default_value').driver
  if key in s:
   var=drv.variables.new();var.name='val';var.type='SINGLE_PROP';var.targets[0].id_type='SCENE';var.targets[0].id=s;var.targets[0].data_path='["'+key+'"]'
  drv.expression=form
  return n.outputs[0]
 def f(self,op,*xs):
  n=self.node('Math',*xs);n.operation=op;return n.outputs[0]
 def mul(self,x,*args):
  for a in args:x=self.f('MULTIPLY',x,a)
  return x
 def add(self,*xs):
  x=xs[0]
  for a in xs[1:]:x=self.f('ADD',x,a)
  return x
 def done(self,out,volume=False):
  self.link(self.out.inputs[int(volume)],out.outputs[0])
  levels={}
  def visit(n,depth):
   if levels.get(n,-1)>=depth:return
   levels[n]=depth
   for z in n.inputs:
    for e in z.links:visit(e.from_node,depth+1)
  visit(self.out,0);row={}
  for n,d in levels.items():
   n.location=(480-d*255,-row.get(d,0)*265);row[d]=row.get(d,0)+1
  return self.mat
def alloy(n,c,metal,rough):
 g=Graph('R11 · '+n);p=g.node('BsdfPrincipled');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 return g.done(p)
def glow(n,c,amount,key='识别灯'):
 g=Graph('R11 · '+n);return g.done(g.node('Emission',(*c,1),g.value(key,'val*('+str(amount)+')')))
rail=alloy('发黑槽壁',(.024,.03,.046),.63,.38)
nickel=alloy('切边',(.36,.40,.43),.86,.35)
chalk=alloy('失光陶金',(.32,.333,.33),.47,.49)
flame=alloy('赭黄标识',(.45,.115,.022),.22,.48)
seal=alloy('密封垫',(.008,.012,.018),.1,.6)
nav=[glow('左舷', (1,.022,.006),14),glow('右舷',(.023,.67,.43),10)]
warm=glow('值班照明',(1,.55,.218),5.1)
white=glow('冷色航标',(.46,.76,1),7.3)
def line_mat(k):
 g=Graph(k+' · 外观流光');u=g.node('Attribute');u.attribute_name='Sweep'
 t=g.value('走时',f'frame*{-.0078-.00033*(int(k)%5)}+{int(k)*.192}')
 ramp=g.f('FRACT',g.add(u.outputs['Fac'],t))
 peak=g.f('POWER',g.f('MAXIMUM',0,g.f('SUBTRACT',1,g.mul(2.2,ramp))),3.8)
 val=g.mul(g.add(.32,g.mul(26,peak)),g.value('舷侧流光','val'))
 col=[(.082,.398,1),(.12,.61,.93),(.18,.54,1)][int(k)%3]
 if k in ['08','17','15','16','24','26']:col=(1,.285,.052)
 return g.done(g.node('Emission',(*col,1),val))
def jet_mat(k,w,h,length):
 g=Graph(k+' · 离子焰');co=g.node('TexCoord').outputs['Generated'];xyz=g.node('SeparateXYZ',co)
 x,y,z=xyz.outputs
 u=g.f('SUBTRACT',1,y)
 xx=g.add(g.mul(x,2),-1);zz=g.add(g.mul(z,2),-1)
 t=g.value('时间',f'frame*.012+{int(k)*1.017}')
 wave=g.node('CombineXYZ',g.mul(xx,1.8),g.add(g.mul(u,6.4),g.mul(t,-1.24)),g.mul(zz,1.8))
 noise=g.node('TexNoise',wave.outputs[0]);noise.inputs['Scale'].default_value=1.51;noise.inputs['Detail'].default_value=3.35;noise.inputs['Roughness'].default_value=.61
 n=g.add(noise.outputs[0],-.5)
 rr=g.add(g.mul(xx,xx),g.mul(zz,zz))
 power=g.mul(rr,g.add(-3.8,g.mul(-5.7,u),g.mul(n,2.2)))
 bulk=g.f('EXPONENT',power);core=g.f('EXPONENT',g.mul(power,3.6))
 fall=g.f('POWER',g.f('MAXIMUM',0,y),2.85)
 damp=g.add(.92,g.mul(.82,n),g.mul(.07,g.f('SINE',g.mul(t,8))))
 lamp=g.value('等离子羽流','val')
 strength=g.mul(g.add(g.mul(core,15),g.mul(bulk,4)),fall,damp,lamp,1/h)
 fade=g.mul(core,y)
 a=g.node('CombineXYZ',g.add(.046,g.mul(.634,fade)),g.add(.343,g.mul(.567,fade)),g.add(.95,g.mul(.05,fade)))
 return g.done(g.node('Emission',a.outputs[0],strength),True)
def linkmesh(name,pts,faces,group,root,materials,indices=None,values=None):
 m=b.data.meshes.new(name)
 inv=root.matrix_world.to_3x3().inverted()
 m.from_pydata([inv@V(p) for p in pts],[],faces)
 for mat in materials:m.materials.append(mat)
 if indices is not None:m.polygons.foreach_set('material_index',np.array(indices,'i'))
 if values is not None:m.attributes.new('Sweep','FLOAT','POINT').data.foreach_set('value',np.array(values,'f'))
 m.update()
 o=b.data.objects.new(name,m);group.objects.link(o);o.parent=root
 return o
class Batch:
 def __init__(self):self.v=[];self.f=[];self.mat=[];self.index=[];self.val=[]
 def box(self,p,x,y,z,w,l,h,mat,phase=0.,bevel=.12):
  i=len(self.v);b0=min(w,l)*bevel;w/=2;l/=2
  ring=[(-w+b0,-l),(w-b0,-l),(w,-l+b0),(w,l-b0),(w-b0,l),(-w+b0,l),(-w,l-b0),(-w,-l+b0)]
  for j in [-1,1]:
   for u,v in ring:
    self.v.append(p+x*u+y*v+z*(h*.5*j));self.val.append(phase)
  self.f.extend([[i+j for j in reversed(range(8))],[i+8+j for j in range(8)]])
  self.f.extend([[i+j,i+(j+1)%8,i+8+(j+1)%8,i+8+j] for j in range(8)])
  if mat not in self.mat:self.mat.append(mat)
  self.index.extend([self.mat.index(mat)]*10)
 def save(self,label):
  a=linkmesh(label,self.v,self.f,col,root,self.mat,self.index,self.val)
  mod=a.modifiers.new('倒角','BEVEL');mod.width=.008;mod.segments=2;mod.harden_normals=True
  return a
def jet(x,y,z,w,h,l,idx):
 y+=.19*h
 l*=rng.uniform(.93,1.09)
 mat=jet_mat(k,w,h,l)
 ps=[];fs=[];M=24
 for j,(t,ratio) in enumerate([(0,.82),(.06,1.),(.45,.92),(.93,.71),(1,.44)]):
  for n in range(M):
   a=tau*n/M
   ps.append((x+cos(a)*w*ratio,y-t*l,z+sin(a)*h*ratio))
  if j:
   for n in range(M):
    a=(j-1)*M+n;c=(j-1)*M+(n+1)%M;fs.append([a,c,c+M,a+M])
 fs.append(list(reversed(range(M))));fs.append(list(range(4*M,5*M)))
 a=linkmesh(k+' · 体积尾焰 %02d'%idx,ps,fs,col,root,[mat]);a.visible_shadow=False
 if hasattr(a.cycles,'volume_step_size'):a.cycles.volume_step_size=max(.14,h*.21)
def ports():
 if k=='01':
  return [(x,-175.55,z,7.2,7.2,112) for x in [-202,-169,169,202] for z in [-12,12]]+[(x,-69.4 if abs(x)<30 else -66.4,4.5 if abs(x)<30 else 0,12,3.6,59) for x in [-50.4,-18.5,18.5,50.4]]
 if role=='通讯舰':return [(-10,-12,-37,3.6,3.6,39)]
 if role in ['攻击舰','战略舰']:return []
 j={'护卫舰':46,'侦察舰':51,'补给舰':10,'预警舰':55}[role]
 a=np.load(D.parent/'Voyage180'/(root.name+'.npz'))
 q=a['p'][a['t'][a['m']==j]].reshape(-1,3);q=q[q[:,1]<q[:,1].min()+6]
 out=[]
 for side in (-1,1):
  h=q[q[:,0]*side>.005]
  x0,y0,z0=h.min(0);x1,y1,z1=h.max(0)
  if role=='补给舰':
   for f in np.split(h[h[:,0].argsort()],np.where(np.diff(np.sort(h[:,0]))>1.6)[0]+1):
    if not len(f):continue
    x,y,z=(f.min(0)+f.max(0))/2;w=np.ptp(f[:,0])*.52
    out.append((x,y,z,w,w*.91,w*11.5))
  else:
   w=(x1-x0)*.52;h0=(z1-z0)*.58
   if role=='侦察舰':w=5.5;h0=1.67
   out.append(((x0+x1)*.5,y0,(z0+z1)*.5,w,h0,{'护卫舰':47,'侦察舰':29,'预警舰':86}[role]))
 return out

def device():
 pref=b.context.preferences.addons['cycles'].preferences;pref.compute_device_type='OPTIX'
 for dev in pref.get_devices_for_type('OPTIX'):dev.use=dev.type=='OPTIX'
 s.cycles.device='GPU'
 s.cycles.denoiser='OPTIX';s.cycles.denoising_use_gpu=True
 s.cycles.use_denoising=True;s.cycles.max_bounces=4;s.cycles.volume_bounces=0;s.cycles.transparent_max_bounces=8;s.cycles.use_adaptive_sampling=True
 s.cycles.adaptive_threshold=.055;s.cycles.adaptive_min_samples=4
 s.cycles.samples=12;s.cycles.sample_clamp_indirect=2.6
 s.render.image_settings.compression=7;s.render.use_persistent_data=True
def trim():
 # Preserve camera visibility in all views. Exclude sky and planet from diffuse bounce sampling.
 for name in ['Sphere','低层云底','中层云脊','高层云顶','高层大气']:
  a=O[name];a.visible_diffuse=False;a.visible_shadow=False
 for a in s.objects:
  if a.type=='LIGHT' and a.data.type=='SUN' and a.name!='Sun' and a.data.energy<1.4:a.data.use_shadow=False
def mount_parts(site):
 side,kind,p,x,y,z,L,w,mn,mx,name=site
 P,X,Y,Z=map(V,(p,x,y,z));A=Batch()
 if k=='21' and kind==1 and side<0:kind=0;w=L*.053
 top=mx+.013*L
 def box(u,v,e,W,B,H,mat,phase=0):
  A.box(P+X*(u*w)+Y*(v*L)+Z*(top+e*L),X,Y,Z,W*w,B*L,H*L,mat,phase)
 A.box(P+Z*((mn+top-.012*L)*.5),X,Y,Z,1.96*w,L,top-mn+.012*L,rail)
 if kind==0:
  box(0,0,.003,1.24,.965,.01,seal)
  for q in (-1,1):box(q*.782,0,.008,.22,.944,.017,nickel)
  count=rng.randint(17,28);gap=.886/count
  for j in range(count):
   t=(j+.5)/count
   box(0,(t-.5)*.885,.012,.73,gap*.78,.011,line,t*.765+.17*side)
  for j in (-1,1):box(0,j*.46,.011,1.86,.057,.021,flame if j*side==1 else chalk)
  a=A.save(k+' / '+str(side)+' · 武器流光 / 非功能性装饰');a['type']='sweep'
 elif kind==1:
  box(0,0,.004,1.86,.95,.012,nickel);box(0,0,.012,1.78,.91,.008,seal)
  box(-.26,0,.024,1.18,.88,.023,chalk if i%3 else rail)
  for n in range(i%3+3):box(-.24,-.24+n*.07,.037,.865,.043,.006,rail)
  for q in [-1,1]:
   box(-.25,q*.377,.044,.906,.018,.019,flame)
   for u in [-.721,.214]:box(u,q*.323,.049,.088,.047,.034,nickel)
  for t in range(6):box(.585,t*.122-.31,.029,.393,.069,.042,rail if t%3 else nickel)
  box(.547,.373,.033,.425,.044,.022,warm)
  # Isolated scuffs at the handle and local broken paint, distinct per hull.
  for u in range(9):box(rng.uniform(-.65,-.28),.265+rng.uniform(-.052,.052),.038,rng.uniform(.018,.068),.009,.007,nickel)
  a=A.save(k+' / '+str(side)+' · 值守检修盖');a['type']='service'
 else:
  box(0,0,.022,1.76,.87,.043,nickel)
  box(0,0,.067,1.58,.78,.057,seal)
  box(0,.125,.119,1.30,.365,.074,nav[int(side==1)])
  box(0,-.19,.12,1.13,.106,.062,white)
  a=A.save(k+' / '+str(side)+' · 舷缘识别灯');a['type']='beacon'
def refinish():
 # slight directional roughness variation, preserve existing coating
 selected=set()
 for k,v in roster.items():
  if k=='01':continue
  for ob in [O[v['object']]]+list(O[v['object']].children):
   if ob.type!='MESH':continue
   for m in ob.data.materials:
    if not m or not m.node_tree or m in selected or m.name.startswith('R11'):continue
    nt=m.node_tree;ns=nt.nodes;p=next((n for n in ns if n.type=='BSDF_PRINCIPLED'),None)
    if not p or p.inputs['Transmission Weight'].default_value>.12 or p.inputs['Emission Strength'].default_value>0.51:continue
    if any(k0 in m.name for k0 in ['窗','玻璃','灯','晶体','导光','流光','散射','发光','辉光','辉边','等离子']):continue
    if not any(t in m.name for t in ['金','白','陶','红','灰','甲','钛','livery','steel','coat','slate','cobalt','patina','graphite','plating','bronze','镍','铁','TRI ','蒙皮','铝','钝化','铬','色带','耐热','装饰','氧化']):continue
    selected.add(m)
    uv=ns.new('ShaderNodeTexCoord');uv.location=(-1480,-1660)
    v0=ns.new('ShaderNodeVectorMath');v0.operation='MULTIPLY';v0.location=(-1230,-1660);v0.inputs[1].default_value=(1.7,.63,1.125);nt.links.new(uv.outputs['Object'],v0.inputs[0])
    n=ns.new('ShaderNodeTexNoise');n.location=(-990,-1660);n.inputs['Scale'].default_value=.39;n.inputs['Detail'].default_value=4.2
    nt.links.new(v0.outputs[0],n.inputs['Vector'])
    rough=p.inputs['Roughness'];ma=ns.new('ShaderNodeMapRange');ma.location=(-755,-1660)
    for a,v in enumerate((.29,.74,-.093,.124)):ma.inputs[a+1].default_value=v
    nt.links.new(n.outputs[0],ma.inputs[0]);add=ns.new('ShaderNodeMath');add.operation='ADD';add.use_clamp=True;add.location=(-487,-1660)
    if rough.is_linked:nt.links.new(rough.links[0].from_socket,add.inputs[0])
    else:add.inputs[0].default_value=max(.28,rough.default_value)
    nt.links.new(ma.outputs[0],add.inputs[1]);nt.links.new(add.outputs[0],rough)
    mix=ns.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.235 if '护卫' in m.name else .14
    mix.location=(-491,-1900);base=p.inputs['Base Color']
    if base.is_linked:nt.links.new(base.links[0].from_socket,mix.inputs[1])
    else:mix.inputs[1].default_value=base.default_value
    nt.links.new(n.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],base)
 return len(selected)
if R==1:
 trim();count=refinish();print('Coatings',count,flush=True)
 top=b.data.collections.new('R11 · 三维光效与舷侧作业设施');s.collection.children.link(top)
 report={}
 for k,v in roster.items():
  root=O[v['object']];role=v['role'];rng=random.Random(2993*int(k));i=int(k)
  col=b.data.collections.new(k+' · '+role+' / 舷侧灯带及羽流');top.children.link(col)
  line=line_mat(k)
  for x in pads[k]['sites']:mount_parts(x)
  if k=='20':
   entry=pads[k]['sites'][2].copy();entry[1]=2;entry[6]*=.33;entry[7]*=.42;entry[2]=list(V(entry[2])+V(entry[4])*.05+V(entry[5])*1.29);entry[8]=-.49;entry[9]=0
   mount_parts(entry)
  if role=='通讯舰':
   A=Batch();A.box(V((-10,-12,-37)),V((1,0,0)),V((0,0,1)),V((0,-1,0)),8.5,8.5,5.5,rail)
   A.box(V((-10,-14.86,-37)),V((1,0,0)),V((0,0,1)),V((0,-1,0)),7,7,.51,nickel)
   A.box(V((-10,-15.24,-37)),V((1,0,0)),V((0,0,1)),V((0,-1,0)),5.9,5.9,.38,white)
   A.save(k+' · 尾端光室')
  ends=ports()
  if role=='通讯舰':ends=[(-10,-15.14,-37,3.6,3.6,40)]
  for j,t in enumerate(ends):jet(*t,j)
  report[k]=dict(ports=ends,sweep=sum(a.get('type')=='sweep' for a in col.objects),lockers=sum(a.get('type')=='service' for a in col.objects),lights=sum(a.get('type')=='beacon' for a in col.objects),role=role)
  print(k,role,len(ends),report[k]['sweep'],flush=True)
 (D/'applied.json').write_text(json.dumps(report,ensure_ascii=False,indent=1,default=float),encoding='utf8')
else:
 exec((D/('pass%d.inc'%R)).read_text(encoding='utf8'))
device();s['精修轮次']=R
b.context.view_layer.update();s.frame_set(1730)
assert not b.utils.blend_paths()
b.ops.wm.save_as_mainfile(filepath=str(D/f'R{R:02d}.blend'),copy=True,compress=True)
