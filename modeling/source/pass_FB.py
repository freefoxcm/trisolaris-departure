picks=[9,19,21]
class Raked(BridgeFore):
 def __init__(self,i):
  Fold.__init__(self,i)
  self.i=i;self.n=i+1;self.v=F_FLEET.index(i);self.freight=i<19;self.zone=0
  for attr,suffix in [('titan','缎面'),('porcelain','瓷釉'),('lip','倒角'),('ox','暗红')]:
   setattr(self,attr,next(j for j,m in enumerate(self.o.data.materials) if m.name.endswith('舰首'+suffix)))
  bm=self.bm;inv=self.ax.inverted()
  bmesh.ops.delete(bm,geom=[u for u in bm.verts if self.zone in u[self.layer]],context='VERTS')
  if not self.freight:return
  drop=[]
  for v in bm.verts:v.tag=False
  for v in bm.verts:
   if v.tag:continue
   p=inv@v.co
   if not (57<p.y<69 and abs(p.z)>17.5 and abs(p.x)>28):continue
   todo=[v];vv=[]
   while todo:
    o=todo.pop()
    if o.tag:continue
    o.tag=True;vv.append(o)
    todo.extend(e.other_vert(o) for e in o.link_edges)
   coords=[inv@o.co for o in vv]
   if len(vv)==16 and min(a.y for a in coords)>59 and min(abs(a.z) for a in coords)>18.1:
    drop.extend(vv)
  print('Clips',i+1,len(drop),flush=True)
  if drop:bmesh.ops.delete(bm,geom=drop,context='VERTS')
 def design(self):
  super().design()
  if self.freight:
   v=self.v
   self.B=B=[20.87,23.6,24.9,21.11][v]
   self.end=h=[7.34,8.12,8.7,7.76][v]
   self.tip=tip=[108.12,108.3,106.25,108.14][v]
   self.start=[75.1,78.2,73.39,77.44][v]
   self.courses=[(34.,22.,11.),(46,31.1,15.25),(53.94,38.93,17.1),(self.A,40.62,19.4),(68.,40.24,19.42),(89.12,33.1,13.78),(tip-3.48,B+4.12,h+1.47),(tip-1.07,B+1.51,h+.86),(tip,B,h)]
   self.cross=[(0,1),(.489,1),(.516,.989),(.811,.806),(.956,.582),(.987,.493),(1,.321),(.991,.271),(.939,.231),(.939,-.112),(.99,-.15),(1,-.218),(.978,-.772),(.843,-.927),(.456,-.965),(0,-.965)]
  else:
   self.courses[2]=(40.61,19.7,11.43)
   self.courses[3]=(49.71,18.6,10.76)
   self.courses[4]=(66.45,15.04,7.51)
 def position(self,u,y,h):
  w,z=self.at(y)
  return (w*u,y,h*z)
 def rings(self):
  tip=self.tip;start=self.start
  rowends=[start,start+(5.14 if self.freight else 3.24),start+(6.73 if self.freight else 4.28)]
  ends=sorted([t[0] for t in self.courses]+rowends)
  rows=[]
  for y in ends:
   w,z=self.at(y)
   p=[(x*w,y,h*z) for x,h in self.cross]
   rows.append(p+[(-x,t,h) for x,t,h in p[-2:0:-1]])
  deck=self.titan if self.freight else self.porcelain
  shoulder=self.lip if self.freight else self.porcelain
  last=None
  for j,row in enumerate(rows):
   now=[self.vertex(q) for q in row]
   if not j:self.face(now[::-1],25)
   else:
    y=(ends[j-1]+ends[j])/2
    m=[deck,self.lip,shoulder,deck,self.titan,self.lip,9,25,34,25,9,self.titan,8,25,9]
    if start<y<rowends[-1]:
     m=m[:2]+[self.ox if y<rowends[1] else self.porcelain]*4+m[6:] if self.freight else [self.ox if y<rowends[1] else self.titan]*6+m[6:]
    if self.freight and y>89.12:m[2]=self.titan;m[3]=self.lip;m[5]=self.titan
    if self.freight and y>tip-3.47:m[0]=9
    if y>tip-1.12:m=[self.lip]*7+m[7:11]+[self.lip]*4
    for k,mat in enumerate(m+m[::-1]):
     u=(k+1)%len(row)
     self.face((last[k],last[u],now[u],now[k]),mat)
   last=now
  self.face(last,25)
 def visor(self):
  P=self.panel;w=self.B;h=self.end;tip=self.tip
  def face(x,v,z):return (x,tip+z,-v)
  P(0,0,-.29,w*.885,h*.704,.574,9,2.41,.126,25,axis=face)
  P(0,0,.232,w*.836,h*.646,.227,34,2.13,.064,25,axis=face)
  if self.freight:
   for d in (-1,1):
    P(w*.402*d,0,.418,w*.391,h*.59,.322,self.titan,1.39,.081,9,axis=face)
    P(w*.41*d,0,.719,w*.306,h*.43,.176,self.lip,1.,.058,25,axis=face)
    for u in [-1,1]:
     P(w*.641*d,u*h*.343,.858,.734,.238,.127,14,.119,.037,9,axis=face)
  else:
   P(0,0,.373,w*.788,h*.547,.217,27,1.83,.064,9,axis=face)
   for d in (-1,1):
    P(w*.54*d,.18,.524,w*.151,.227,.109,28,.196,.028,axis=face)
  for d in (-1,1):
   y0=self.A+1.26
   y1=tip-2.89
   for j in range(10 if self.freight else 8):
    t=y0+(y1-y0)*j/(11 if self.freight else 8)
    if self.freight and j in (0,1,4,8):continue
    width=1.97 if self.freight else 1.49
    h0=.298 if self.freight else .211
    self.spine([(y,d*(self.at(y)[0]*(.939 if self.freight else .921)+.071),.19,.154,h0) for y in (t,t+width)],28 if (j+self.v)%4 else 3,.55)
 def panelrun(self,d,u0,u1,y0,y1,mat,b=.08,h=.35):
  # Project to each local hull plane. Split the plates only at the crease lines.
  def p(u,y,offset):
   a,c=next((a,c) for a,c in zip(self.cross,self.cross[1:]) if a[0]<=u<=c[0])
   r=a[1]+(c[1]-a[1])*(u-a[0])/(c[0]-a[0])
   x,t,z=self.position(d*u,y,r)
   return (x,t,z+offset)
  rows=[]
  for t in sorted([y0,y0+.19,y1-.19,y1]+[y for y,w,z in self.courses if y0+.22<y<y1-.22]):
   e=t==y0 or t==y1
   f=u0+(.012 if e else 0);g=u1-(.012 if e else 0)
   row=[p(f,t,h-b if e else h),p(g,t,h-b if e else h),p(g,t,-b),p(f,t,-b)]
   rows.append(row if d==1 else row[::-1])
  self.shell(rows,mat,9)
 def detail(self):
  P=self.panel;B=self.spine
  if self.freight:
   for d in (-1,1):
    # Sloping connection to the forward cargo mounts.
    rows=[]
    for y,r,k,z,l in [(50.7,37.7,28.41,12.9,-12.8),(54.02,43.31,28.,15.22,-14.38),(60.74,43.14,28.21,16.3,-15.02),(65.,42.53,27.68,16.51,-15.55),(77.52,39.57,24,14.55,-13.61),(86.13,34.26,21.1,11.47,-10.02)]:
     vals=[(k,z),(r-3.44,z-.67),(r,z-4.01),(r,l+2.47),(r-2.47,l),(k,l)]
     rows.append([(d*x,y,h) for x,h in (vals if d==1 else vals[::-1])])
    m=[self.titan,self.lip,self.titan,9,25,25];self.skin(rows,m if d==1 else [25,9,self.titan,self.lip,self.titan,25])
    def cheek(u,v,h):
     return (d*(42.53-(v-65)*2.96/12.52+h),v,-d*u)
    P(.85,71.1,-.26,10.13,5.32,.521,25,1.46,.123,9,axis=cheek)
    P(.85,71.1,.23,9.79,4.96,.262,self.lip,1.17,.074,9,axis=cheek)
    P(.45,69.21,.44,8.79,2.44,.164,self.titan,.861,.05,9,axis=cheek)
    P(1.,74.51,.447,8.68,.84,.115,self.ox,.33,.042,axis=cheek)
    for a in (6.64,-5.65):
     P(a,69.29,.57,.43,1.47,.116,14,.32,.041,9,axis=cheek)
    for a,c in [(68.31,88.79),(89.42,self.tip-3.99)]:
     self.panelrun(d,.01,.464,a,c,self.titan if c<90 else self.lip,.074,.28)
    self.panelrun(d,.539,.789,68.57,self.start-.47,self.titan)
    self.panelrun(d,.539,.791,self.start+7.07,self.tip-4.03,self.titan)
    self.panelrun(d,.579,.741,91.1,self.tip-5.73,9,.034,.453)
    for j in range(5):
     y=92.12+j*1.61
     self.panelrun(d,.594,.724,y,y+.84,25,.052,.57)
    B([(y,d*x,z,dx,h) for y,x,z,dx,h in [(34.,20.,13.7,4.43,1.71),(48.2,22.13,15.3,6.76,2.72),(55.2,22.37,16.47,7.26,2.74),(62.1,21.78,17.94,6.22,1.86),(68.73,20.4,17.48,4.91,.87)]],self.titan,.56,9)
  else:
   for d in (-1,1):
    self.panelrun(d,.027,.451,49.86,self.start-.4,8,.051,.149)
    self.panelrun(d,.019,.465,self.start+4.63,self.tip-3.18,self.lip,.048,.194)
    self.panelrun(d,.536,.782,self.start+4.63,self.tip-3.18,self.titan,.06,.189)
    self.panelrun(d,.555,.748,67.51,self.tip-4,25,.055,.258)
    def top(x,y,h):return (x,y,self.at(y)[1]+h)
    P(3.23*d,70.28,.17,1.43,2.29,.168,25,.591,.047,9,axis=top)
    P(3.23*d,70.28,.283,1.18,2.03,.133,self.titan,.4,.042,9,axis=top)
    for k in (-1,1):
     P(3.2*d,70.28+k*1.32,.369,.69,.171,.104,21,.102,.027,axis=top)
for fi in F_FLEET:Raked(fi).build()
# end FB
