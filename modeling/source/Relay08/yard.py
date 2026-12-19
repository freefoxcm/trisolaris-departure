import bpy as b,sys,math,random,time,json
from math import sin,cos,pi,tau,sqrt,radians as rad
from mathutils import Vector as V,Matrix,Quaternion
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from orbit import init,cameras,main,aux
init();s=b.context.scene;cams=cameras()
rev=int(sys.argv[sys.argv.index('--')+1])
R=random.Random(408);U=R.uniform;C=R.choice
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))
def col(name):
 c=b.data.collections.new(name);s.collection.children.link(c);return c
hull=col('08  ∙  白鹭   /   双桅天线');ring=col('08  ∙  方位阵列');dock=col('08  ∙  交接舱');lamp=col('08  ∙  舱灯');sky=col('轨道  /  恒星与云海');wing=col('R3  /  编队远景')
def obj(n,m,c):
 o=b.data.objects.new(n,m);c.objects.link(o);return o
def linktree(m):
 m.use_nodes=True;t=m.node_tree
 def node(typ,x,y=0):
  q=t.nodes.new('ShaderNode'+typ);q.location=(x,y);return q
 def L(a,p):t.links.new(a,p)
 return t,node,L
def mat(n,c,metal=.4,rough=.34,weather=True,power=0,glass=0):
 m=b.data.materials.new(n);m.diffuse_color=(*c,1)
 t,N,L=linktree(m);q=t.nodes.get('Principled BSDF');q.location=(520,20);t.nodes.get('Material Output').location=(820,20)
 def val(a,v):q.inputs[a].default_value=v
 val('Base Color',(*c,1));val('Roughness',rough);val('Metallic',metal)
 if power:val('Emission Color',(*c,1));val('Emission Strength',power)
 if glass:val('Transmission Weight',glass);val('IOR',1.48)
 if weather:
  uv=N('TexCoord',-1280).outputs['Object']
  def noise(scale,y,vec):
   a=N('TexNoise',-795,y);L(vec,a.inputs[0]);a.inputs['Scale'].default_value=scale;a.inputs['Detail'].default_value=5.5;a.inputs['Roughness'].default_value=.66;return a.outputs[0]
  v=N('VectorMath',-1030,440);v.operation='MULTIPLY';v.inputs[1].default_value=(1.07,.92,.85);L(uv,v.inputs[0])
  a=noise(.32,440,v.outputs[0]);f=noise(17,-70,uv)
  def ramp(src,x,y,A,B,lo,hi):
   r=N('ValToRGB',x,y);L(src,r.inputs[0]);e=r.color_ramp.elements
   for k,z,co in [(0,lo,A),(1,hi,B)]:e[k].position=z;e[k].color=(*co,1)
   return r.outputs[0]
  v1=ramp(a,-500,480,[i*.64 for i in c],[i*1.07 for i in c],.25,.6)
  r=ramp(f,-500,180,[rough*.58]*3,[min(1,rough*1.67)]*3,.27,.72)
  L(r,q.inputs['Roughness'])
  ao=N('AmbientOcclusion',-450,-120);ao.inputs['Distance'].default_value=.64;ao.samples=2;ao.only_local=True
  mix=N('MixRGB',140,420);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.68;L(v1,mix.inputs[1]);L(ao.outputs[0],mix.inputs[2]);L(mix.outputs[0],q.inputs[0])
  bump=N('Bump',140,-150);bump.inputs['Strength'].default_value=.34;bump.inputs['Distance'].default_value=.007 if rough<.4 else .024
  L(f,bump.inputs['Height']);L(bump.outputs[0],q.inputs['Normal'])
 return m
white=mat('硅酸盐白釉',(.78,.793,.76),.28,.38);grey=mat('旧釉',(.55,.605,.617),.38,.39);ice=mat('陶瓷',(.69,.727,.726),.24,.36);cream=mat('旧补片',(.73,.69,.62),.31,.44)
skins=[white,white,white,grey,ice,ice,cream]
blue=mat('靛青氧化层',(.055,.139,.215),.54,.31);steel=mat('钛',(.265,.31,.34),.8,.31);silver=mat('铣削窄边',(.62,.665,.68),.89,.23)
dark=mat('石墨',(.052,.067,.074),.7,.39);black=mat('密封材料',(.012,.016,.021),.24,.55)
gold=mat('金属薄膜',(.7,.35,.081),.81,.41);rust=mat('旧安全橙',(.72,.145,.033),.29,.44);yellow=mat('琥珀漆',(.98,.49,.068),.41,.39)
pv=mat('砷化镓',(.025,.055,.095),.52,.21);glass=mat('石英窗',(.47,.64,.71),.23,.08,False,0,.86)
warm=mat('舱灯',(1,.52,.21),.1,.27,False,5);hot=mat('卤素',(1,.79,.51),.1,.23,False,4);cool=mat('冷白',(.45,.8,1),.1,.22,False,3.7)
red=mat('航标',(1,.031,.006),0,.25,False,9);green=mat('信标',(.02,1,.74),0,.25,False,6)
def light(n,p,d,e,color,w,h=None,c=lamp):
 l=b.data.lights.new(n,'AREA' if w else 'SUN');o=obj(n,l,c);o.location=p;o.rotation_euler=V(d).to_track_quat('-Z','Y').to_euler();l.color=color;l.energy=e
 if w:l.shape='RECTANGLE';l.size=w;l.size_y=h or w
 return o
class Batch:
 def __init__(self):self.v=[];self.f=[];self.m=[];self.s=[]
 def face(self,idx,m,sm=False):self.f.append(idx);self.m.append(m);self.s.append(sm)
 def loft(self,rings,m,sm=False,caps=True):
  a=len(self.v);n=len(rings[0])
  for j,row in enumerate(rings):
   closed=not caps and j==len(rings)-1
   if not closed:self.v.extend(row)
   if not j:continue
   p=a+n*(j-1)
   for i in range(n):
    u=p+i;v=p+(i+1)%n;step=a-p if closed else n;self.face((u,v,v+step,u+step),m[i] if type(m)==list else m,sm)
  if caps:
   k=m[0] if type(m)==list else m
   self.face(tuple(reversed(range(a,a+n))),k);self.face(tuple(range(len(self.v)-n,len(self.v))),k)
 def save(self,n,c=hull,bevel=0):
  mesh=b.data.meshes.new(n);mesh.from_pydata(self.v,[],self.f);mesh.update()
  slots=list(dict.fromkeys(self.m))
  for m in slots:mesh.materials.append(m)
  idx={m:i for i,m in enumerate(slots)}
  mesh.polygons.foreach_set('material_index',[idx[m] for m in self.m]);mesh.polygons.foreach_set('use_smooth',self.s)
  o=obj(n,mesh,c)
  if bevel:
   md=o.modifiers.new('倒角 • 精铣','BEVEL');md.width=bevel;md.segments=2;md.limit_method='ANGLE';md.angle_limit=.54;md.harden_normals=True
  self.__init__();return o
B=Batch()
def box(p,w,m,r=0,axes=(X,Y,Z)):
 a,d,h=axes;x,y,z=[k*.5 for k in w];p=V(p)
 r=min(r,x*.92,y*.92)
 vs=[(-x+r,-y),(x-r,-y),(x,-y+r),(x,y-r),(x-r,y),(-x+r,y),(-x,y-r),(-x,-y+r)] if r else [(-x,-y),(x,-y),(x,y),(-x,y)]
 B.loft([[p+a*u+d*v+h*i for u,v in vs] for i in (-z,z)],m)
def basis(k):
 k=V(k).normalized();a=(Z if abs(k.z)<.96 else X).cross(k).normalized();return a,k.cross(a),k
def rod(p,q,r,m,n=10,r2=None):
 p=V(p);q=V(q);a,d,h=basis(q-p);w=[cos(i*tau/n)*a+sin(i*tau/n)*d for i in range(n)]
 B.loft([[t+v*k for v in w] for t,k in [(p,r),(q,r2 or r)]],m,True)
def hoop(p,k,r,th,m,n=48):
 a,d,h=basis(k);p=V(p)
 B.loft([[p+(a*cos(i*tau/n)+d*sin(i*tau/n))*(r+th*cos(j*pi/4))+h*th*sin(j*pi/4) for j in range(7,-1,-1)] for i in range(n+1)],m,True,False)
def beam(p,q,w,h,m,rr=0):
 p=V(p);q=V(q);a,d,k=basis(q-p);box((p+q)*.5,(w,h,(q-p).length),m,rr,(a,d,k))
def path(v,r,m,n=8):
 for a,d in zip(v,v[1:]):rod(a,d,r,m,n)
def sample(z,P):
 for a,d in zip(P,P[1:]):
  if z<=d[0]:break
 u=(z-a[0])/(d[0]-a[0]);return [x+(y-x)*u for x,y in zip(a[1:],d[1:])]
def fac(a):return math.copysign(abs(a)**.74,a)
def pt(z,a,k=0):
 x,w,d=sample(z,P);return V((x+(w+k)*fac(cos(a)),y0+(d+k)*fac(sin(a)),z))
def vane(z0,z1,a1,a2,k,m,n=5,sl=0,dep=.22):
 def row(a):
  z=z0+sl*cos(a);u=z1+sl*cos(a)
  return [pt(z,a,k-dep),pt(z,a,k),pt(u,a,k),pt(u,a,k-dep)]
 B.loft([row(a2-(a2-a1)*i/n) for i in range(n+1)],m)
for P,y0,title in [(main,0,'主桅'),(aux,-6,'副桅')]:
 B.loft([[pt(z,i*tau/64,-.24) for i in range(64)] for z,*_ in P],dark,True)
 B.save(title+' / 承力内胆')
 cuts=[]
 for (z,*_),(e,*_) in zip(P,P[1:]):
  num=max(1,round((e-z)/U(5.8,10)))
  cuts.extend([z+(e-z)*i/num for i in range(num)])
 cuts.append(P[-1][0])
 for j,(z,e) in enumerate(zip(cuts,cuts[1:])):
  w=sample((z+e)/2,P)[1]
  n=(16 if w>8 else 12 if w>4 else 8)
  for i in range(n):
   a=i*tau/n;end=(i+1)*tau/n;g=.019/w
   m=C(skins)
   if i in (0,n//2) and w>5:m=C([steel,blue,dark])
   if P==main and (z in [-49,-56] or (-62<z<-49)):m=dark
   if P==main and ((57<=z<90) or (-161<z<-145)):m=blue
   if P==aux and -26<=z<-11:m=steel
   if -44<=z<-25 and P==main and i in (2,3,4,5):m=steel
   k=U(-.038,.061)
   vane(z+.05,e-.05,a+g,end-g,k,m,5,0,.33)
   if w<2:continue
   if U(0,1)<.32:
    f=U(.22,.65);vane(z+.27,z+.5,a+g*4,a+(end-a)*f,k+.04,C([grey,blue,dark,steel]),3,0,.08)
   if U(0,1)<.25 and e-z>3:
    l=a+(end-a)*.13;t=l+(end-a)*.35
    vane(z+.64,z+1.77,l,t,k+.054,dark,3,0,.09)
    for u in range(5):vane(z+.69+u*.21,z+.755+u*.21,l,t,k+.12,steel,3,0,.15)
   if i%4==2 and U(0,1)<.32:
    for u in range(5):
     l=a+(end-a)*(.09+u*.165);vane(e-1.1,e-.61,l,l+(end-a)*.115,k+.07,C([pv,pv,warm,cool,black]),2,0,.12)
 B.save(title+' / 浮动隔热瓦与百叶',hull,.027)
 for a in (.07,pi+.07):
  for d,m in [(.04,silver),(.09,steel),(.15,dark)]:
   path([pt(z,a+d,.12) for z,*_ in P],.103 if d<.1 else .19,m)
 for end,sg in [(P[-1],1),(P[0],-1)]:
  z,x,w,d=end;p=V((x,y0,z))
  for l,r,m in [(1.3,w*.83,steel),(2,.42,black),(1.4,.35,ice),(7,.15,silver),(5,.064,dark)]:
   q=p+Z*sg*l;rod(p,q,r,m,16);p=q
  rod(p,p+Z*sg*.43,.13,red)
  for i in range(3):
   u=V((sin(2.094*i),cos(2.094*i),0));q=V((x,y0,z))+u*.45;rod(q,q+sg*Z*U(3,7)+u*1.2,.073,steel)
 B.save(title+' / 波导与测距杆')
# Diametral truss and swept braces
for a,e in [(-89,-18),(-1,32),(43,89)]:
 for y in [-2.2,2.2]:
  for z in [-4,.25]:rod((a,y,z),(e,y,z),.39,silver,12)
  n=round((e-a)/4)
  path([V((a+i*(e-a)/n,y,-4 if i%2 else .25)) for i in range(n+1)],.26,steel)
 for z in [-4.4,.7]:box(((a+e)/2,0,z),(e-a,6,.73),ice,.35)
 for i in range(a,e,5):
  box((i,0,-1.9),(1.3,5.6,5.3),C(skins),.33)
  box((i+1.7,0,.9),(1.7,4,.6),dark,.16)
box((38,-4,-2),(13,14,8),ice,2)
for i in [-1,1]:
 a=V((-12,i*4,-56));d=V((38,-6+i*3,-9));beam(a,d,3.3,5.3,ice,.59);beam(a+Z*2.64,d+Z*2.64,2.2,2.4,blue,.45)
 for x in range(1,12):
  p=a.lerp(d,x/12);v=(d-a).normalized();beam(p,p+v*.17,3.49,5.45,steel,.37)
beam((-12,0,-56),(38,-6,-9),5,5,dark)
B.save('双桅 / 桁架和承力叉',hull,.065)
