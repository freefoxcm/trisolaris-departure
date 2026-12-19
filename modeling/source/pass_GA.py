picks=[10,20,21]
G_GROUP=(8,9,17,18,19,20)
def gparts(p):
 bm=p.bm;inv=p.ax.inverted()
 for v in bm.verts:v.tag=False
 for v in bm.verts:
  if v.tag:continue
  todo=[v];vv=[]
  while todo:
   u=todo.pop()
   if u.tag:continue
   u.tag=True;vv.append(u);todo.extend(e.other_vert(u) for e in u.link_edges)
  coords=[inv@u.co for u in vv]
  lo,hi=[tuple(op(q[k] for q in coords) for k in range(3)) for op in (min,max)]
  yield vv,lo,hi
class GFore(Fold):
 def __init__(self,i):
  super().__init__(i);self.i=i;self.n=i+1;self.v=G_GROUP.index(i);self.zone=0
  for attr,suffix in [('titan','缎面'),('porcelain','瓷釉'),('lip','倒角'),('ox','暗红')]:
   setattr(self,attr,next(j for j,m in enumerate(self.o.data.materials) if m.name.endswith('舰首'+suffix)))
 def trim(self):
  drop=[]
  if self.i>=19:drop=[v for v in self.bm.verts if self.zone in v[self.layer]]
  else:
   for vv,lo,hi in gparts(self):
    r=max(abs(lo[0]),abs(hi[0]))
    old=self.zone not in vv[0][self.layer]
    canopy=lo[1]>16.7 and hi[1]<=90.1 and hi[1]>30 and hi[2]>17.5 and lo[2]>10.8 and r<17.6
    rail=not old and lo[1]>32 and hi[1]<69 and lo[2]>10 and r>25 and len(vv)==40
    if (old and canopy) or rail:drop.extend(vv)
  bmesh.ops.delete(self.bm,geom=drop,context='VERTS')
  self.zone=self.o.vertex_groups.new(name='精修 · 前舱上层' if self.i<19 else '精修 · 前部船壳').index if self.i<19 else 0
  print('Replaced',self.n,len(drop),flush=True)
 def cargo(self):
  v=self.v;P=self.panel
  yc=[48.1,49.92,50.81,48.94][v];W=[23.31,22.78,22.02,24.9][v]
  H=[26.51,26.93,27.45,25.73][v]
  # A single transverse bridge. Shoulder surfaces blend the cargo coaming into the foredeck.
  floor=[(26.3,11.2,13.09),(32.61,17.45,17.76),(yc-10.34,W+.46,20.16),(yc-5,W+3.1,21.17),(yc+9.3,W+3.51,21.57),(yc+13.2,W+2.41,21.15),(70.,21.78,19.18),(76.,17.13,16.4)]
  rows=[]
  for y,w,t in floor:
   half=[(0,t),(.65*w,t),(.89*w,t-1.41),(w,t-4.01),(.913*w,10.47),(0,9.21)]
   rows.append([(x,y,z) for x,z in half]+[(-x,y,z) for x,z in half[-2:0:-1]])
  self.skin(rows,[self.titan,self.titan,self.lip,25,9,9,25,self.lip,self.titan,self.titan])
  # Octagonal horizontal courses with a recessed wraparound glazed clerestory.
  def course(dx,dy,cy,corner,z):
   return [(x,y+cy,z) for x,y in [(dx,-dy+corner),(dx,dy-corner),(dx-corner,dy),(-dx+corner,dy),(-dx,dy-corner),(-dx,-dy+corner),(-dx+corner,-dy),(dx-corner,-dy)]]
  courses=[(W+1.3,16.74,yc,6.63,15.11,9),(W+1,16.12,yc,6.51,19.1,25),(W-.71,14.88,yc,6.14,H-5.02,self.titan),(W-2.04,13.01,yc,5.68,H-4.47,self.lip),(W-2.39,12.7,yc,5.48,H-4.19,9),(W-2.92,12.19,yc,5.25,H-4.07,34),(W-3.15,11.92,yc,5.1,H-2.52,27),(W-2.47,12.41,yc,5.2,H-2.28,25),(W-2.46,12.45,yc,5.31,H-1.96,9),(W-4.67,10.45,yc-.41,4.24,H-.23,self.titan),(W-5.18,10.04,yc-.39,4.13,H,self.lip)]
  for j,(x,y,cy,r,z,slot) in enumerate(courses):
   now=[self.vertex(a) for a in course(x,y,cy,r,z)]
   if j==0:self.face(now[::-1],25)
   else:
    for k in range(8):self.face((prev[k-1],prev[k],now[k],now[k-1]),slot)
   prev=now
  self.face(now,self.titan)
  for d in (-1,1):
   # Lights are behind the upper lip and interrupted by solid frame sections.
   for j in range(5):
    t=yc-5.67+2.53*j
    self.spine([(u,d*(W-2.99),H-3.27,.153,.282) for u in (t,t+1.81)],28 if j!=v else 3,.27)
   for j in range(5):
    P(d*(1.47+2.29*j),yc+12.06,H-3.62,.806,.19,.602,28 if j!=3 else 3,.091,.064)
  P(0,yc-.23,H-.198,W-6.11,8.95,.314,9,3.76,.075,25)
  P(0,yc-.23,H+.061,W-6.48,8.61,.214,self.lip,3.51,.069,9)
  P(0,yc-4.71,H+.238,W-7.24,1.03,.106,self.ox,.43,.038,9)
  P(-2+v,yc+1.47,H+.237,7.61,3.82,.194,25,1.13,.046,9)
  P(-2+v,yc+1.47,H+.389,7.32,3.59,.16,self.titan,1.02,.041,9)
  for d in (-1,1):
   P(d*(W-9.61),yc+1.93,H+.22,.74,3.47,.21,9,.42,.063,25)
  self.finish()
 def watch(self):
  # Low forebody with its widest section set under the ring and a swept planform.
  variant=self.i==20
  self.tip=t=68.8 if variant else 69.72
  self.width=fw=7.84 if variant else 6.97
  self.fore=stations=[(6.81,12.76,6.74),(18.73,18.09,8.88),(29.27,21.41,10.13),(37.4,21.72,10.49),(43.74,20.61,10.03),(50.71,18.26,8.46),(56.27,16.02,7.11),(61.62,13.04,5.53),(t-2.24,fw+2.38,3.69),(t-.66,fw+.81,3.19),(t,fw,2.81)]
  if variant:
   self.fore=[(y,w*(1.0 if y>61 else .946),z*.959) for y,w,z in stations]
  self.shell_watch();self.watch_detail();self.finish()
 def at(self,y):
  a,b=next(((a,b) for a,b in zip(self.fore,self.fore[1:]) if y<=b[0]),self.fore[-2:])
  c=(y-a[0])/(b[0]-a[0]);return [u+c*(v-u) for u,v in zip(a[1:],b[1:])]
 def shell_watch(self):
  self.keys=[(0,1),(.448,1),(.512,.979),(.793,.743),(.962,.392),(.993,.321),(1,.096),(.974,-.006),(.948,-.065),(.948,-.298),(.993,-.369),(.914,-.613),(.591,-.934),(.415,-.987),(0,-1)]
  for j,(y,w,z) in enumerate(self.fore):
   half=[(x*w,y,k*z) for x,k in self.keys]
   now=[self.vertex(a) for a in half+[(-x,t,h) for x,t,h in half[-2:0:-1]]]
   if j==0:self.face(now[::-1],25)
   else:
    m=[self.titan,self.lip,self.porcelain,self.titan,self.lip,8,9,25,34,9,self.titan,25,9,25]
    if j==6:m[2:5]=[self.ox]*3
    if j in (9,10):m[0:4]=[self.lip,8,self.titan,25]
    for k,slot in enumerate(m+m[::-1]):
     h=(k+1)%28
     self.face((prev[k],prev[h],now[h],now[k]),slot)
   prev=now
  self.face(now,25)
 def skinpanel(self,d,l,r,a,b,ma,H=.17):
  def pt(f,y,h):
   w,z=self.at(y)
   p,q=next((p,q) for p,q in zip(self.keys,self.keys[1:]) if p[0]<=f<=q[0])
   return (w*d*f,y,z*(p[1]+(q[1]-p[1])*(f-p[0])/(q[0]-p[0]))+h)
  rows=[]
  for y in sorted([a,a+.14,b-.14,b]+[y for y,w,z in self.fore if a+.18<y<b-.18]):
   edge=y in (a,b);k=.014 if edge else 0.
   row=[pt(l+k,y,H-.046*edge),pt(r-k,y,H-.046*edge),pt(r,y,-.091),pt(l,y,-.091)]
   rows.append(row if d==1 else row[::-1])
  self.shell(rows,ma,9)
 def watch_detail(self):
  P=self.panel;t=self.tip
  for d in (-1,1):
   self.skinpanel(d,.012,.428,36.22,49.87,self.titan)
   self.skinpanel(d,.012,.428,50.02,58.22,self.lip)
   self.skinpanel(d,.012,.428,58.39,t-3.04,self.titan)
   self.skinpanel(d,.543,.763,39.42,50.21,8)
   self.skinpanel(d,.542,.766,56.58,t-3.29,self.porcelain)
   self.skinpanel(d,.114,.321,52.61,57.02,25,.294)
   for j in range(5):
    a=41.45+j*2.83
    self.spine([(y,d*(self.at(y)[0]*.948+.066),-.152*self.at(y)[1],.134,.215) for y in [a,a+1.44]],28 if j!=1 else 3,.45)
  def face(x,z,h):return (x,t+h,-z)
  P(0,.23,-.379,self.width*.76,.967,.513,9,.453,.079,25,axis=face)
  P(0,.23,.072,self.width*.68,.583,.123,34,.32,.036,9,axis=face)
  # Consistent rake for every layer of the front edge.
  for v in self.bm.verts:
   if self.zone in v[self.layer]:
    x,y,z=v.co;v.co.y-=min(1.,max(0.,(y-40.)/24.))*(.93*z+.86)
 def build(self):
  self.trim()
  if self.i<19:self.cargo()
  else:self.watch()
for gi in G_GROUP:GFore(gi).build()
s['修订说明']='三体舰队 · 预警舰前部体量与补给舰舰桥重构。'
# end GA
