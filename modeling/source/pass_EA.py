picks=[5,11,13]
E_CHOICES=(1,4,10,12)
class Breakwater(Fold):
 def __init__(self,i):
  assert i in E_CHOICES
  super().__init__(i)
  self.i=i;self.n=i+1;self.v=E_CHOICES.index(i)
  self.zone=self.o.vertex_groups.new(name='背部 · 后甲板').index
  assert self.zone==1
  self.cut()
  self.titan=self.alloy('缎面',(.104,.131,.157),.65,.396)
  self.lip=self.alloy('倒角',(.264,.282,.285),.718,.352)
  self.porcelain=self.alloy('瓷釉',(.416,.414,.38),.318,.454)
  self.ox=self.alloy('暗红',(.281,.037,.016),.296,.421)
 def alloy(self,name,c,metal,rough):
  mats=self.o.data.materials
  mt=mats[24].copy();mats.append(mt);mt.name='三体舰队 · %02d 后甲板%s'%(self.i+1,name)
  nt=mt.node_tree;q=bs(mt);new=nt.nodes.new;ln=nt.links.new
  for k in ['Base Color','Roughness','Metallic','Normal']:
   for l in list(q[k].links):nt.links.remove(l)
  q['Metallic'].default_value=metal;q['Specular IOR Level'].default_value=.295
  co=new('ShaderNodeTexCoord');scale=new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=(2.83,.365,2.53)
  ln(co.outputs['Object'],scale.inputs[0]);noise=new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=.94;noise.inputs['Detail'].default_value=5.;noise.inputs['Roughness'].default_value=.62
  ln(scale.outputs[0],noise.inputs[0])
  ramp=new('ShaderNodeValToRGB');ln(noise.outputs[0],ramp.inputs[0])
  for e,m,f in zip(ramp.color_ramp.elements,[.91,1.035],[.241,.74]):e.position=f;e.color=(*(z*m for z in c),1)
  ln(ramp.outputs[0],q['Base Color'])
  remap=new('ShaderNodeMapRange');remap.inputs[1].default_value=.26;remap.inputs[2].default_value=.73;remap.inputs[3].default_value=rough-.031;remap.inputs[4].default_value=rough+.047
  ln(noise.outputs[0],remap.inputs[0]);ln(remap.outputs[0],q['Roughness'])
  bevel=new('ShaderNodeBevel');bevel.samples=4;bevel.inputs['Radius'].default_value=.095*S;ln(bevel.outputs[0],q['Normal'])
  for n,x,y in [(co,-1440,910),(scale,-1220,910),(noise,-987,910),(ramp,-711,1050),(remap,-680,774),(bevel,-420,562)]:n.location=(x,y)
  return len(mats)-1

 def cut(self):
  inv=self.ax.inverted();bm=self.bm
  for v in bm.verts:v.tag=False
  drop=[]
  for v in bm.verts:
   if v.tag:continue
   todo=[v];vv=[]
   while todo:
    u=todo.pop()
    if u.tag:continue
    u.tag=True;vv.append(u)
    todo.extend(e.other_vert(u) for e in u.link_edges)
   if 0 in v[self.layer]:continue
   xy=[inv@u.co for u in vv]
   lo=min(q.y for q in xy);hi=max(q.y for q in xy)
   h=max(q.z for q in xy);base=min(q.z for q in xy);radius=max(abs(q.x) for q in xy)
   dorsal=hi<9.1 and hi>-69 and lo<0 and h>12.95 and base>2. and radius<31
   ridge=20.85<radius<21.34 and -36<lo<-17 and base>10.0
   flank=self.n==11 and radius>40 and lo<-80 and h>12.91
   if dorsal or ridge or flank:drop.extend(vv);continue
   if self.n==11 and len(vv)==1248 and 18<h<19 and lo<-54:
    for u,q in zip(vv,xy):
     if q.y<.3:
      q.z-=max(0.,q.z-10.32)*min(1.,(.3-q.y)/9)
      u.co=self.ax@q
   if self.n!=11 and len(vv)==864 and 37<radius<37.5 and lo<-89:
    for u,q in zip(vv,xy):
     if q.y<12:
      a=min(1.,(12-q.y)/18)
      q.x*=1-.114*a;q.z-=a*max(0.,q.z-7.2)*.67
      u.co=self.ax@q
  print('Removed',self.n,len(drop),flush=True)
  assert len(drop)>1350
  bmesh.ops.delete(bm,geom=drop,context='VERTS')
 def build(self):
  V=self.v
  self.z=z=[18.41,20.62,17.32,21.04][V]
  self.w=w=[24.6,25.84,22.39,23.78][V]
  self.a=a=[-54.,-51.,-57.,-47.][V]
  self.c=c=[-24.,-21.,-27.,-22.][V]
  self.stations=[(-76.81,12.0,10.7),(-71.34,17.4,12.32),(a-2.8,w-.78,z-.89),(a,w,z),(c,w,z),(c+3.3,w-1.44,z-.81),(-8.2,16.21,14.27),(-3.26,13.58,12.11),(-.66,11.19,10.18)]
  rows=[]
  for y,width,top in self.stations:
   # The double return underneath the machined rim forms a real shadow line.
   f=min(1.,(top-6)/9)
   side=[(0,top),(.541,top),(.567,top-.157),(.796,top-2.54*f),(.934,top-2.84*f),(.949,top-3.22*f),(.947,top-3.64*f),(.892,top-3.89*f),(.892,top-5.01*f),(.956,top-5.19*f),(1,top-5.77*f),(.972,5.77),(.736,5.15),(0,5.12)]
   rows.append([(width*x,y,h) for x,h in side]+[(-width*x,y,h) for x,h in side[-2:0:-1]])
  m=[self.titan,self.lip,self.titan,8,0,9,25,34,25,9,24,9,25]
  self.skin(rows,m+m[::-1])
  for d in (-1,1):
   # Bridge cheeks seat into the top edge of the existing hull.
   width=[34.13,34.65,35.37,33.84][V]
   B=self.spine
   B([(t,d*x,h,r,q) for t,x,h,r,q in [(-90,24.7,5.4,4.1,2.34),(-80,26.5,6.2,6.91,3.23),(-60,27.15,6.81,width-27.15,3.78),(-37,26.18,6.24,width-25.87,4.65),(-19,23.77,6.38,width-25.9,4.43),(-4,20.8,6.71,9.,3.65),(9,17.8,6.4,7.6,3.9)]],25,.57,9)
   B([(t,d*x,h,r,q) for t,x,h,r,q in [(-70,17.8,9.37,1.55,1.71),(a-2.4,w-1.6,z-7.91,4.05,2.11),(a,w-1.34,z-7.33,4.4,2.41),(c,w-1.34,z-7.33,4.4,2.41),(-10,17.24,10.,4.11,1.83),(.21,14,9.42,2.66,1.91)]],self.titan,.73,9)
   for j in range(8):
    t=a+3.21+(c-a-7)*j/7
    B([(y,d*w*.894,z-4.44,.186,.266) for y in (t,t+1.41)],28 if (j+V)%4 else 3,.55)
  self.clad()
 def clad(self):
  z,w,a,c=self.z,self.w,self.a,self.c
  x=w*.506
  def sheet(t0,t1,m):
   self.panel(0,(t0+t1)/2,z-.17,x,(t1-t0)/2,.39,m,1.18,.086,9)
  sheet(a+.58,a+6.13,self.ox)
  sheet(a+6.27,a+8.26,self.porcelain)
  sheet(a+8.4,c-.48,self.lip)
  P=self.panel
  P(0,c-10.17,z+.16,7.25,6.26,.26,9,1.88,.081,25)
  P(0,c-10.17,z+.38,6.83,5.81,.3,self.titan,1.67,.082,25)
  for d in (-1,1):
   P(d*5.1,c-10.17,z+.629,.31,3.6,.212,25,.17,.057,9)
   def plane(x,y,h):
    return (x,y,z-.157-(abs(x)-w*.567)*2.383/(w*.229)+h)
   for u,v,m in [(a+.47,a+6.13,self.ox),(a+6.27,a+8.26,self.porcelain),(a+8.4,c-.51,self.titan)]:
    P(d*w*.681,(u+v)/2,-.14,w*.108,(v-u)/2,.353,m,.41,.082,9,axis=plane)
   P(d*w*.682,c-8.3,.137,w*.079,5.74,.29,34,.722,.081,9,axis=plane)
   for j in range(5):
    P(d*w*.682,c-12.32+2.04*j,.329,w*.06,.53,.315,self.lip if j!=1 else 3,.2,.08,9,axis=plane)
  # The broad plate runs down the aft slope into the number panel.
  def roof(x,y,h):return (x,y,z-.89+(y-a+2.8)*(z-.89-12.32)/(a-2.8+71.34)+h)
  pts=[(-7.,-69.21),(7.,-69.21),(w*.497,a-6.43),(w*.44,a-3.76),(-w*.44,a-3.76),(-w*.497,a-6.43)]
  self.lid(pts,lambda x,y:roof(x,y,-.103)[2],.42,self.titan,9,.094)
  self.finish()
for ei in E_CHOICES:Breakwater(ei).build()
s['修订说明']='三体舰队 · 02、05、11、13 号护卫舰的后甲板与侧肩整形。'
# end EA
