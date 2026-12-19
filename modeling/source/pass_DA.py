picks=[6,8,16]
D_SQUAD=(5,6,7,14,15,16)
class Delta(Fold):
 def __init__(self,i):
  assert i in D_SQUAD
  super().__init__(i)
  self.i=i;self.v=(i-5)%9;self.port=i>10
  self.a=[26.84,28.8,21.17][self.v]
  self.w=[34.9,34.55,43.4][self.v]+(-1.72 if i>10 else .0)
  self.start=[-71.55,-73.1,-72.45][self.v]+(1.14 if self.port else 0.)
  self.up=[-.8,2.62,.68][self.v] *(-.6 if i==14 else 1)
  self.taper=[4.4,2.17,8.1][self.v]
  self.stations=[(self.start,self.w*.87,8.21,-7.68),(self.start+.61,self.w*.91,8.7,-8.05),(self.start+4.7,self.w*.947,9.68,-8.77),(-54,self.w,11.44,-9.52),(-43,self.w*.982,12.17,-10.34),(-26,self.w*.905,12.59,-10.68),(-12,self.a*1.123,12.96,-10.01),(-2,self.a*1.053,13.91,-9.79),(7,self.a*.99,14.11,-9.32),(12.4,self.a*.935,12.18,-8.31)]
 def section(self,t):
  A,C=next(((a,c) for a,c in zip(self.stations,self.stations[1:]) if t<=c[0]),self.stations[-2:])
  u=(t-A[0])/(C[0]-A[0])
  return [a+u*(c-a) for a,c in zip(A[1:],C[1:])]
 def along(self,f,t):
  return t-max(0,min(1,(-t-12)/54))*(self.taper*max(0,(abs(f)-.47)/.53))
 def pt(self,f,t,h=0.):
  w,z,bot=self.section(t);u=abs(f);v=self.up*min(1.,max(0.,(-t-7)/39))
  keys=[(0,z+.39),(.39,z),(.64,z-1.24),(.902,z-5.14+v),(.976,z-6.6+v),(1,z-7.53+v)]
  a,c=next(((l,r) for l,r in zip(keys,keys[1:]) if u<=r[0]),keys[-2:])
  y=self.along(f,t)
  return (w*f,y,a[1]+(c[1]-a[1])*(u-a[0])/(c[0]-a[0])+h)
 def band(self,d,left,right,t0,t1,base,height,mat,edge=9,skew=0):
  # Cladding follows the same breakpoints as the underlying cross sections.
  fs=sorted(set([left,right]+[f for f in [.39,.64,.902,.976] if left+.001<f<right-.001]))
  ts=sorted(set([t0,t0+.168,t1-.168,t1]+[t for t,*_ in self.stations if t0+.19<t<t1-.19]))
  rows=[]
  for j,t in enumerate(ts):
   k=.007 if j in (0,len(ts)-1) else 0;pts=[]
   for f in fs:
    u=f+k if f==left else f-k if f==right else f
    pts.append(self.pt(d*u,t+skew*(f-left),base+height-(.074 if k else 0)))
   pts.extend([self.pt(d*f,t+skew*(f-left),base) for f in fs[::-1]])
   rows.append(pts if d>0 else pts[::-1])
  self.shell(rows,mat,edge)
 def hullring(self,t):
  w,z,bt=self.section(t);v=self.up*min(1.,max(0.,(-t-7)/39))
  half=[self.pt(f,t) for f in (0,.39,.64,.902,.976,1)]
  for f,k in [(.997,.21+v),(.957,-.15+v),(.932,-1.32+v),(.966,-1.91+v),(.927,-3.21+v),(.631,bt+1.7),(.393,bt),(0,bt-.47)]:
   half.append((w*f,self.along(f,t),k))
  return half+[(-x,y,h) for x,y,h in half[-2:0:-1]]
 def cut(self):
  # The CZ forward shell is in its own deform group. Discard the old aft mesh islands.
  bm=self.bm;ax=self.ax.inverted()
  vdrop=[v for v in bm.verts if 0 not in v[self.layer]]
  assert len(vdrop)>2000
  bmesh.ops.delete(bm,geom=vdrop,context='VERTS')
  for v in bm.verts:v.tag=False
  trash=[]
  for v in bm.verts:
   if v.tag:continue
   vv=[];todo=[v]
   while todo:
    u=todo.pop()
    if u.tag:continue
    u.tag=True;vv.append(u)
    todo.extend(e.other_vert(u) for e in u.link_edges)
   if max((ax@u.co).y for u in vv)<-10:trash.extend(vv)
  if trash:bmesh.ops.delete(bm,geom=trash,context='VERTS')
  self.zone=self.o.vertex_groups.new(name='尾段 · 后掠船壳').index
 def lightskin(self,color,energy,label):
  m=self.o.data.materials[4].copy();m.name='三体舰队 · %02d %s'%(self.i+1,label);q=bs(m)
  q['Emission Color'].default_value=(*color,1);q['Emission Strength'].default_value=energy
  q['Base Color'].default_value=(*color,1)
  self.o.data.materials.append(m);return len(self.o.data.materials)-1
 def body(self):
  cold=self.lightskin((.058,.325,.721),2.54,'尾缘内壁')
  hot=self.lightskin((.294,.696,1),4.71,'尾缘光带')
  def ring(pts):return [self.vertex(p) for p in pts]
  def join(near,far,ma):
   for j in range(26):
    k=min(j,25-j)
    self.face([near[j],near[(j+1)%26],far[(j+1)%26],far[j]],ma if isinstance(ma,int) else ma[k])
  first=last=ring(self.hullring(self.start))
  for t,w,z,bottom in self.stations[1:]:
   now=ring(self.hullring(t));join(last,now,21 if t==self.start+.61 else [24,8,13,0,8,25,9,34,21,9,24,25,9]);last=now
  self.face(last,9)
  # A continuous, swept, recessed light well between two broad chined skins.
  def outline(dep,fw,ht,crank=1.):
   half=[]
   for u,r in [(0,.8),(.435,.94),(.843,1),(.927,.974),(.981,.63),(1,.36),(1,.12),(.994,-.25),(.97,-.47),(.935,-.82),(.873,-.98),(.683,-1),(.39,-.88),(0,-.706)]:
    half.append((self.w*u*fw,self.start+dep-crank*abs(u)*2.13,r*ht+.11))
   return half+[(-x,y,z) for x,y,z in half[-2:0:-1]]
  last=first
  for dep,fw,h,k,slot in [(-.07,.782,5.23,1,25),(-.38,.761,5.01,1,0),(-.36,.734,4.61,1,9),(.12,.708,4.34,1,21),(.53,.692,4.16,1,1),(2.31,.666,3.86,.9,25),(2.45,.648,3.68,.9,3),(4.79,.604,2.87,.72,9),(5.11,.59,2.72,.7,cold),(5.29,.571,2.18,.7,9),(6.6,.548,1.78,.64,cold)]:
   cur=ring(outline(dep,fw,h,k));join(cur,last,slot);last=cur
  self.face(last[::-1],hot)
  for d in (-1,1):
   for j,x in enumerate((.09,.41,.635)):
    self.spine([(self.start+dep,d*self.w*(x-.012*dep),.12,w,h) for dep,w,h in [(-x*2,.38,3.58),(.58,.69,3.91),(4.5,.51,3.09),(6.67,.29,2.21)]],25,.49,21)
   # Primary swept wing shields, separated by a dark return.
   for f0,f1 in ((.416,.626),(.656,.881)):
    for j,(a,c) in enumerate([(self.start+2.11,-55.34),(-54.92,-35.01),(-34.69,-14.22),(-13.87,-3.01)]):
     self.band(d,f0,f1,a,c,-.23,.57,24 if j!=1 else 13,9,-3.22)
   self.band(d,.681,.851,-51.6,-47.01,.28,.263,32,33,-3.22)
   self.band(d,.681,.851,-46.74,-45.72,.27,.27,17,25,-3.22)
   for t in [-63.42,-59.33,-55.23,-49.64,-45.57]:
    w,z,bt=self.section(t)
    self.panel(d*(w-.024),self.along(1,t),.52+self.up,.168,1.02,.496,28 if int(abs(t))%3 else 3,.14,.064)
  return self
for di in D_SQUAD:
 yard=Delta(di);yard.cut();yard.body();yard.finish()
s['修订说明']='三体舰队 · 攻击舰后掠尾段与内收光带。保留 CZ 舰首、编队位置及镜头。'
# end DA
