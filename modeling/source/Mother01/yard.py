import bpy as b, numpy as np, bmesh, sys,random,math,time
from math import sin,cos,pi,tau,sqrt
from mathutils import Vector as V
from pathlib import Path
D=Path(__file__).resolve().parent
import faulthandler
trace=(D/'diagnostics.log').open('w')
faulthandler.dump_traceback_later(24,repeat=True,file=trace)
sys.path.insert(0,str(D))
import camera as cine
s=b.context.scene
rev=int(sys.argv[sys.argv.index('--')+1])
R=random.Random(16452)
U=R.uniform;C=R.choice
o=s.objects['Mothership'];m=o.data;root=o.parent
s.frame_set(820)
def collection(name):
 c=b.data.collections.new(name);s.collection.children.link(c);return c
ships=collection('01  /  舰体总成');light=collection('02  /  工作照明');sky=collection('03  /  行星与日光')
def move(x,c):
 for old in list(x.users_collection):old.objects.unlink(x)
 c.objects.link(x)
for x in sorted(list(s.objects),key=lambda a:2 if a.parent and a.parent!=root else 1 if a.parent else 0,reverse=True):
 if x==o:x.parent=None;move(x,ships)
 elif x==root:continue
 elif not x.parent and x.type in ('MESH','LIGHT'):move(x,sky)
 elif x.parent==root and x.type=='LIGHT':
  x.parent=o;l=x.data;l.energy/=25e6
  if l.type=='AREA':l.size/=5000;l.size_y/=5000
  else:l.shadow_soft_size/=5000
  move(x,light)
 else:b.data.objects.remove(x,do_unlink=True)
b.data.objects.remove(root,do_unlink=True)
for c in list(b.data.collections):
 if c not in [ships,light,sky]:b.data.collections.remove(c)
b.data.orphans_purge(do_recursive=True)
s.name='01  /  交班时刻'
for key in list(s.keys()):del s[key]
s['版本']='R3 · 01 / '+str(rev);s['比例']='独立拍摄，1 BU = 1 m，Y 向舰艏，Z 向上'
s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
s.render.engine='CYCLES';s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=-.27
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8'
s.render.use_motion_blur=True;s.render.motion_blur_shutter=.46
s.render.use_persistent_data=True
s.cycles.samples=32;s.cycles.max_bounces=6;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=3;s.cycles.transmission_bounces=4;s.cycles.transparent_max_bounces=8
s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.035;s.cycles.adaptive_min_samples=8
s.cycles.filter_width=1.35
s.cycles.use_animated_seed=False
s.cycles.sample_clamp_indirect=4
s.cycles.denoiser='OPENIMAGEDENOISE'
s.render.filepath='//frames/Watch-'
cine.gpu()
cams=cine.setup()
for i,x in enumerate(sky.objects):
 if x.type=='LIGHT' and x.name=='Sun':
  x.data.angle=.016;x.data.energy=9.9
  x.rotation_euler=(-V((3.6,5.2,3.0))).to_track_quat('-Z','Y').to_euler()
 if x.type=='LIGHT' and x.name.startswith('Sun.'):x.data.energy*=.62
def area(name,loc,aim,w,h,power,color):
 a=b.data.lights.new(name,'AREA');a.shape='RECTANGLE';a.size=w;a.size_y=h;a.energy=power;a.color=color
 x=b.data.objects.new(name,a);light.objects.link(x);x.parent=o;x.location=loc;x.rotation_euler=(V(aim)-V(loc)).to_track_quat('-Z','Y').to_euler()
 return x
def paint(name,color,metal,rough,grime=.47):
 a=b.data.materials.new(name);a.diffuse_color=(*color,1);a.use_nodes=True
 nt=a.node_tree;n=nt.nodes;L=nt.links.new
 def node(typ,x,y):
  u=n.new('ShaderNode'+typ);u.location=(x,y);return u
 p=n.get('Principled BSDF');p.location=(450,250);n.get('Material Output').location=(810,250)
 q=p.inputs;q['Metallic'].default_value=metal
 uv=node('TexCoord',-1280,180).outputs['Object']
 def noise(coord,scale,y,detail):
  r=node('TexNoise',-820,y);L(coord,r.inputs[0]);r.inputs['Scale'].default_value=scale;r.inputs['Detail'].default_value=detail;r.inputs['Roughness'].default_value=.64
  return r.outputs[0]
 v=node('VectorMath',-1050,0);v.operation='MULTIPLY';v.inputs[1].default_value=(2.9,.44,1.2);L(uv,v.inputs[0])
 a1=noise(uv,.091,440,5);a2=noise(v.outputs[0],1.13,25,4);a3=noise(uv,16,-410,2)
 mix=node('MixRGB',-580,380);mix.inputs[0].default_value=.41;L(a1,mix.inputs[1]);L(a2,mix.inputs[2])
 ro=node('ValToRGB',-302,410);L(mix.outputs[0],ro.inputs[0])
 for k,z,f in [(0,.312,1-grime),(1,.681,1+grime)]:
  el=ro.color_ramp.elements[k];el.position=z;el.color=(*(val*f for val in color),1)
 L(ro.outputs[0],q['Base Color'])
 rm=node('MapRange',-240,128);L(a2,rm.inputs[0]);rm.inputs[1].default_value=.25;rm.inputs[2].default_value=.76;rm.inputs[3].default_value=rough-.118;rm.inputs[4].default_value=rough+.161;L(rm.outputs[0],q['Roughness'])
 bu=node('Bump',-55,-260);bu.inputs['Distance'].default_value=.007;bu.inputs['Strength'].default_value=.24;L(a3,bu.inputs['Height']);L(bu.outputs[0],q['Normal'])
 return a
M=list(m.materials)
def pmat(*args):
 M.append(paint(*args));return len(M)-1
pearl=pmat('复合陶瓷 · 亚白',(.398,.394,.37),.38,.39,.31)
fog=pmat('钛灰 · 旧涂层',(.241,.248,.247),.54,.385,.42)
ash=pmat('烧蚀灰',(.108,.126,.142),.68,.365,.52)
iron=pmat('磷化衬层',(.036,.043,.054),.57,.49,.68)
al=pmat('切削铝',(.43,.419,.38),.87,.274,.46)
cu=pmat('受热紫铜',(.251,.118,.058),.79,.343,.57)
och=pmat('铬黄 · 检修',(.613,.281,.047),.36,.368,.55)
red=pmat('铁红 · 标线',(.39,.045,.014),.42,.39,.56)
rub=pmat('炭黑 · 密封胶',(.014,.017,.022),.09,.55,.46)
def glow(name,rgb,power):
 a=b.data.materials.new(name);a.use_nodes=True;q=a.node_tree.nodes['Principled BSDF'].inputs
 q['Base Color'].default_value=(*rgb,1);q['Emission Color'].default_value=(*rgb,1);q['Emission Strength'].default_value=power;M.append(a);return len(M)-1
warm=glow('钨丝工作灯',(1,.478,.178),6);ice=glow('船坞冷光',(.51,.78,1),4)
class Group:
 def __init__(self):
  self.v=[];self.f=[];self.k=[];self.sm=[]
 def loft(self,rings,k,smooth=False):
  j=len(self.v);n=len(rings[0]);fs=[tuple(range(j+n-1,j-1,-1))]
  for row in rings:
   assert len(row)==n
   self.v.extend(row)
  for h in range(len(rings)-1):
   u=j+h*n
   fs.extend((u+i,u+(i+1)%n,u+(i+1)%n+n,u+i+n) for i in range(n))
  fs.append(tuple(range(len(self.v)-n,len(self.v))))
  self.f.extend(fs);self.k.extend([k]*len(fs));self.sm.extend([False]+[smooth]*(len(fs)-2)+[False])
 def end(self,name,bv=.055,seg=2):
  mesh=b.data.meshes.new(name);mesh.from_pydata(self.v,[],self.f)
  idx={i:j for j,i in enumerate(sorted(set(self.k)))}
  for i in idx:mesh.materials.append(M[i])
  mesh.polygons.foreach_set('material_index',[idx[i] for i in self.k]);mesh.polygons.foreach_set('use_smooth',self.sm);mesh.update()
  obj=b.data.objects.new(name,mesh);obj.parent=o;ships.objects.link(obj)
  if bv:
   r=obj.modifiers.new('加工圆角','BEVEL');r.width=bv;r.segments=seg;r.limit_method='ANGLE';r.angle_limit=.47;r.harden_normals=True;r.use_clamp_overlap=True
   w=obj.modifiers.new('加权法线','WEIGHTED_NORMAL');w.keep_sharp=True
  self.__init__();return obj
g=Group()
def corners(w,d,c):
 x=w*.5;y=d*.5;c=min(c,x*.83,y*.83)
 if c<=0:return [(-x,-y),(x,-y),(x,y),(-x,y)]
 return [(-x+c,-y),(x-c,-y),(x,-y+c),(x,y-c),(x-c,y),(-x+c,y),(-x,y-c),(-x,-y+c)]
def box(x,y,z,w,d,h,k,c=0):
 g.loft([[(x+a,y+j,z+f*h*.5) for a,j in corners(w,d,c)] for f in (-1,1)],k)
def beam(rows,k):
 g.loft([[(x+a,y,z-j) for a,j in corners(w,h,c)] for y,x,z,w,h,c in rows],k)
def strut(a,b,w,h,k,c=0):
 a=V(a);b=V(b);r=(b-a).to_track_quat('Z','Y').to_matrix()
 g.loft([[j+r@V((p,q,0)) for p,q in corners(w,h,c)] for j in (a,b)],k)
def line(a,b,r,k,n=12,rb=None):
 a=V(a);b=V(b);d=(b-a).to_track_quat('Z','Y').to_matrix()
 g.loft([[pt+d@V((radius*cos(tau*j/n),radius*sin(tau*j/n),0)) for j in range(n)] for pt,radius in [(a,r),(b,rb or r)]],k,True)
def pipe(pts,r,k,n=10):
 for a,b0 in zip(pts,pts[1:]):
  dv=(V(b0)-V(a)).normalized()*(r*.36)
  line(V(a)-dv,V(b0)+dv,r,k,n)
def bolt(x,y,z,r=.155,k=al):
 line((x,y,z-.056),(x,y,z+.061),r*1.41,iron,12);line((x,y,z+.015),(x,y,z+.145),r,k,6)
def rails(a,b,z,k=ash):
 length=(b-a).length;n=math.ceil(length/2.6)
 for j in range(n+1):
  x,y=a.lerp(b,j/n)
  line((x,y,z-.14),(x,y,z+1.1),.053,k,8)
 for h in (.53,1.09):line((*a,z+h),(*b,z+h),.061,k,8)
def run(name):exec(compile((D/name).read_text(encoding='utf8'),str(D/name),'exec'),globals())
run('refit.py')
for i in range(2,rev+1):run('pass%d.py'%i)
run('output.py')
faulthandler.cancel_dump_traceback_later()
