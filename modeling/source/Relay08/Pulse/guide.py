import bpy as b,sys,math,random,ast,json
from math import sin,cos,pi,tau,sqrt,radians as rad
from mathutils import Vector as V,Matrix,Quaternion
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
from orbit import main,aux,gpu
s=b.context.scene
fleet='Relay' in s.objects
rev=int(sys.argv[sys.argv.index('--')+1])
R=random.Random(241);U=R.uniform;C=R.choice
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))
hull=next(c for c in s.collection.children if '双桅天线' in c.name)
for file in ['yard','aperture','bay']:
 code=(D.parent/(file+'.py')).read_text(encoding='utf-8-sig')
 module=ast.parse(code)
 module.body=[n for n in module.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name not in ('light','label','dish')]
 exec(compile(module,file,'exec'))
B=Batch()
deck=col('08  ∙  检修附件与接口')
traces=col('08  ∙  流光  /  光导与阵元')
rails=col('08  ∙  流光  /  金属导槽')
steel,dark,black,blue,grey,white,ice,silver,gold,rust,yellow,pv,hot,warm,red=[b.data.materials[m] for m in ('钛','石墨','密封材料','靛青氧化层','旧釉','硅酸盐白釉','陶瓷','铣削窄边','金属薄膜','旧安全橙','琥珀漆','砷化镓','卤素','舱灯','航标')]
# Animated emission is evaluated in path distance coordinates at the shaded point.
def signal(name,period,peak,phase=0):
 m=b.data.materials.new('08 光导  /  '+name);m.diffuse_color=(.01,.63,1,1)
 t,N,L=linktree(m);t.nodes.remove(t.nodes.get('Principled BSDF'))
 a=N('Attribute',-1020,180);a.attribute_name='Uplink';a.label='波导相位  /  Uplink'
 time=N('Value',-1020,-70);time.label='周期  /  %.2f s'%period;time.name='Clock'
 v=time.outputs[0]
 # Exact uniform motion at integer frames, extended across the whole fleet timeline.
 for f in range(0,s.frame_end+3):
  v.default_value=phase+(f-1)/(period*s.render.fps);v.keyframe_insert('default_value',frame=f)
 def op(kind,x,u,v=None):
  n=N('Math',x,140);n.operation=kind;L(u,n.inputs[0])
  if v:L(v,n.inputs[1])
  return n.outputs[0]
 frac=op('FRACT',-596,op('SUBTRACT',-800,v,a.outputs['Fac']))
 ramp=N('ValToRGB',-382,180);L(frac,ramp.inputs[0]);r=ramp.color_ramp;r.interpolation='EASE';r.elements.remove(r.elements[-1])
 for i,(pos,c) in enumerate([(0,(.009,.295,1)),(.018,(.16,.96,1)),(.05,(.005,.74,1)),(.145,(.001,.228,.78)),(.34,(.0004,.042,.29)),(.59,(.0002,.013,.079)),(.92,(.0002,.013,.079)),(.978,(.001,.067,.41)),(1,(.009,.295,1))]):
  e=r.elements.new(pos) if i else r.elements[0];e.position=pos;e.color=(*c,1)
 emit=N('Emission',-50,160);emit.name='Power';emit.label='峰值辐亮度';emit.inputs['Strength'].default_value=peak;L(ramp.outputs[0],emit.inputs[0])
 out=t.nodes.get('Material Output');out.location=(201,163);L(emit.outputs[0],out.inputs['Surface'])
 m.cycles.emission_sampling='NONE'
 m['脉冲周期_秒']=period;m['起始相位']=phase;m['峰值']=peak
 return m
outer=signal('01 · 外环发射',1.68,29,.15)
inner=signal('02 · 内环回传',2.21,15,.61)
uplink=signal('03 · 主桅上行',1.86,22,.31)
down=signal('04 · 副桅下行',2.3,17,.75)
feed=signal('05 · 馈源同步',1.42,16,.22)
bay=signal('06 · 气闸通信',2.48,10,.73)
G=Batch();phase=[]
def beamline(rows,coords,m):
 for row,f in zip(rows,coords):phase.extend([f]*len(row))
 G.loft(rows,m)
def line(n):
 o=G.save(n,traces);v=o.data.attributes.new('Uplink','FLOAT','POINT');assert len(v.data)==len(phase);v.data.foreach_set('value',phase)
 o['说明']='顶点 Uplink 储存沿程相位。材质 Clock 为时间，Power 为峰值。'
 phase.clear()
def annular(a,e,section,steps,cycles,m):
 angles=[a+(e-a)*j/steps for j in range(steps+1)]
 beamline([[polar(q,r,z) for r,z in reversed(section)] for q in angles],[cycles*(q-119)/333 for q in angles],m)
start=119;end=452
for i in range(54):
 a=start+i*333/54;e=a+333/54
 # Dark machined beds support a sloped light guide visible from above and from the edge.
 band(a+.01,e-.01,[(101.68,1.62),(102.71,1.62),(102.78,3.47),(101.28,4.49),(100.65,4.28),(100.65,3.74)],dark,8)
 tile(a+.04,e-.04,102.44,102.83,2.03,2.04,.21,silver,8)
 tile(a+.04,e-.04,100.73,101.14,4.43,4.59,.19,steel,8)
 band(a+.01,e-.01,[(81.22,-2.1),(82.66,-2.1),(84.4,1.11),(82.19,1.08),(81.22,.32)],dark,8)
 tile(a+.08,e-.08,83.54,84.05,1.16,1.24,.28,steel,7)
 for j in range(3):
  l=a+(e-a)*j/3+.07;u=l+(e-a)/3-.14
  annular(l,u,[(101.38,3.74),(102.64,2.33),(102.87,2.33),(102.87,3.37),(101.49,4.39),(101.2,4.29)],4,3.55,outer)
  annular(l,u,[(81.19,-1.47),(81.45,-1.47),(82.86,1.17),(82.24,1.19),(81.1,.27)],4,-2.58,inner)
  tile(l-.051,l+.028,101,102.98,4.67,3.33,1.41,steel if j==0 else black,2)
  if j==0:
   tile(l+.11,l+.87,98.7,100.71,4.16,4.49,.79,blue,3)
   for r in (99.16,100.2):
    p=polar(l+.48,r,4.29);rod(p-Z*.35,p+Z*.31,.132,silver,8)
   for j1 in range(4):
    t=l+1.08+.219*j1
    tile(t,t+.103,98.53,100.53,3.99,4.38,.49,rust if i%9==0 else steel,1)
 # Underside secured waveguide
 tile(a+.06,e-.06,88.72,90.61,-2.76,-2.21,1.49,dark,8)
 annular(a+.18,e-.18,[(89.18,-4.23),(90.12,-3.98),(90.12,-3.74),(89.18,-3.88)],7,3.55,outer)
for a,sg in [(119,-1),(452,1)]:
 k=polar(a+90*sg,1,0);u=polar(a,1,0)
 for j in range(9):
  p=polar(a,83.55+2*j,-2.33+j*.575)
  if j in [0,8]:
   rod(p+.37*k,p+1.62*k,.47,silver,20,.29);rod(p+1.62*k,p+1.87*k,.29,black,16,.16)
   hoop(p+.81*k,k,.477,.095,rust)
  if j in [2,5,6]:
   rod(p+.22*k,p+.73*k,.64,dark,12);hoop(p+.75*k,k,.51,.08,steel,24)
   for m in [-1,1]:
    q=p+Z*m*.84;beam(q+k*.08,q+k*.86,.41,.27,grey,.07)
  if j in [1,3,4,7]:
   for h in [-1,1]:
    q=p+Z*h*1.49;rod(q+k*.23,q+k*.76,.224,steel,8);rod(q+k*.76,q+k*.83,.142,black,6)
  if j in [3,7]:
   p=p+1.9*Z;rod(p-.3*k,p+.83*k,.3,steel);rod(p+.83*k,p+.97*k,.199,rust)
B.save('C 环 / 切削护唇、导向销和扇区锁扣',rails,.021)
line('光路 A / 环面 · 外侧导光脊与内返通道')
# Tapered masts and the lower keel feed. All profiles remain in vessel local coordinates.
for P,y0,limits,kind in [(main,0,[(-245,-72),(-63,-55),(-43,-7),(5,57),(60,123)],uplink),(aux,-6,[(-46,-18),(6,99)],down)]:
 for sg in [-1,1]:
  for i,(z0,z1) in enumerate(limits):
   a0=rad(50 if P==main else 64)+(pi if sg<0 else 0)
   n=max(2,round((z1-z0)/6.3))
   for j in range(n):
    l=z0+j*(z1-z0)/n;u=z0+(j+1)*(z1-z0)/n
    mid=(l+u)/2;_,w,d=sample(mid,P)
    width=min(1.61,max(.68,w*.175));an=width/(w+.2)*1.41
    a=a0+.12*sin(mid*.037)
    vane(l+.015,u-.015,a-an*.78,a+an*.78,.32,dark,7,0,.58)
    for q in [-1,1]:
     v=a+an*q*.693;vane(l+.06,u-.06,v-an*.081,v+an*.081,.408,steel if j%4 else silver,2,0,.31)
    vane(l+.02,l+.26,a-an*.83,a+an*.83,.49,grey,6,0,.6)
    if j%4==0:
     vane(l+.29,l+.66,a-an*.68,a+an*.68,.42,steel,6,0,.34)
     for h in range(3):
      vane(l+.7+h*.37,l+.87+h*.37,a-an*1.7,a-an*.75,.24,rust if j%8==0 else blue,3,0,.34)
    coords=[l+(.78 if j%4==0 else .32),u-.11]
    for v0,v1 in [(a-an*.51,a-an*.01),(a+an*.14,a+an*.38)]:
     def row(v):
      z,q=coords
      return [pt(z,v,.29),pt(z,v,.407),pt(q,v,.407),pt(q,v,.29)]
     angles=[v1+(v0-v1)*k/4 for k in range(5)]
     vals=[(z/(76 if kind==uplink else -62)+sg*.09) for z in coords]
     G.loft([row(v) for v in angles],kind)
     phase.extend([vals[0],vals[0],vals[1],vals[1]]*len(angles))
  # segmented secondary bus
  if P==main:
   for z,e in [(-126,-82),(-21,-11),(16,46),(97,112)]:
    a=rad(131)+(pi if sg<0 else 0)
    for j in range(e-z):
     k=z+j;vane(k+.01,k+.99,a-.11,a+.11,.26,dark,3,0,.43)
     if j%7 in (0,1):continue
     low=(k+.1)/-41;high=(k+.79)/-41
     G.loft([[pt(k+.1,v,.22),pt(k+.1,v,.32),pt(k+.79,v,.32),pt(k+.79,v,.22)] for v in [a+.044,a,a-.044]],down)
     phase.extend([low,low,high,high]*3)
B.save('纵桅 / 分段式导槽、旁路和分线匣',rails,.023)
line('光路 B / 双塔 · 上行、下行与腹鳍')
