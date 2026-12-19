picks=[120,21,20]
class Meridian(Fold):
 def __init__(self,i):
  super().__init__(i);self.i=i;self.n=i+1;self.alt=i==20
  assert i in (19,20)
  self.zone=0
  self.o.vertex_groups[0].name='宽体船腹 · 分层主甲板'
  self.arm=45;self.edge=51;self.dark=9;self.trim=48;self.grey=50;self.red=53
  self.bay=-46.2 if self.alt else -43.5
  self.beam=39.8 if self.alt else 41.3
  self.nose=74.9 if self.alt else 76.5
 def cut(self):
  drop=[]
  for vv,a,c in gparts(self):
   # Retain all original ring assemblies and the two aft exhaust sockets.
   keep=0 not in vv[0][self.layer] and (c[2]>=20 or (a[1]<-80 and c[1]<-53 and a[2]>-7.4))
   if not keep:drop.extend(vv)
  print('Clearing lower body',self.n,len(drop),flush=True)
  bmesh.ops.delete(self.bm,geom=drop,context='VERTS')
 def side(self,d):
  return lambda u,y,h:(d*h,y,-d*u)
 def deck(self,stations,shape,layout):
  rows=[]
  for y,w,z,h in stations:
   side=[(w*x,y,z+h*k) for x,k in shape]
   rows.append(side+[(-x,t,k) for x,t,k in side[-2:0:-1]])
  self.skin(rows,layout+layout[::-1])
 def body(self):
  W=self.beam;N=self.nose
  # Structural box with inward chines and a deep recessed waist.
  self.deck([(-82.8,16.81,0,7.42),(-78.4,20.11,-.5,9.5),(-65.,30.,-1.1,12.66),(-53.,W-8.6,-2.83,13.8),(-32.,W-8.6,-2.83,13.8),(36,W-8.6,-2.83,13.8),(52.41,W-9.8,-2.9,13.47),(N-5.4,24.1,-1.41,10.46),(N,17.8,-.32,8.07)],
   [(0,1),(.76,1),(.94,.86),(1,.58),(1,-.62),(.89,-.91),(.68,-1),(0,-1)],[9,48,9,34,9,25,9])
  # Cantilevered promenade and cap plate.
  self.deck([(-78.4,18,6,2.76),(-68.24,29.6,6.91,3.2),(-51.6,W-1,8.94,4.19),(-39,W,9.21,4.42),(35,W,9.21,4.42),(49.92,W-1,8.94,4.19),(N-6,30.44,7.46,3.29),(N-1.37,24.9,6.94,2.94)],
   [(0,1),(.72,1),(.89,.87),(.977,.56),(1,.33),(1,-.31),(.973,-.49),(.93,-.51),(.89,-1),(0,-1)],[24,45,48,51,9,45,47,25,9])
  # Continuous projecting belt above the inset service run.
  self.deck([(-77.,20.,1.36,1.74),(-65,32,2.16,1.69),(-51,W+.29,2.47,1.67),(-34,W+1.11,2.64,1.52),(43.,W+1.11,2.64,1.52),(58.,W-.7,2.12,1.53),(N-4.,32.,1.21,1.42),(N+.76,25.,.94,1.38)],
   [(0,1),(.905,1),(.993,.837),(1,.57),(1,-.52),(.992,-.74),(.933,-.96),(0,-1)],[9,50,51,45,51,48,9])
  # Stepped rearward mounting plinth under the original ring.
  self.deck([(-53,14.33,11.4,1.55),(-40,23.3,13.62,3.95),(-23,28.91,14.12,5.63),(17.,28.91,14.12,5.63),(43,25.02,13.83,4.48),(56,18.,12.6,3.33),(66,14.,8.61,1.87)],
   [(0,1),(.83,1),(.96,.67),(1,.46),(.977,.25),(.922,.21),(.925,-.46),(.78,-1),(0,-1)],[25,45,50,48,9,34,9,25])
  for d in (-1,1):
   B=self.spine;P=self.panel
   B([(t,d*x,z,w,h) for t,x,z,w,h in [(-43,16.9,16.34,4.6,2.93),(-37,17.,18.5,7.4,4.8),(33,17.,18.5,7.4,4.8),(42.31,16.81,17.91,6.18,5.4),(48,15.3,15.11,4.7,2.12)]],9,.68,48)
   self.promenade(d);self.cassette(d);self.rotor(d);self.pontoon(d)
  self.bow()
 def promenade(self,d):
  W=self.beam;S=self.side(d);P=self.panel
  # Shadow box set behind the deck overhang.
  P(-5.17,-.9,W-10,2.76,48.91,8.65,9,1.41,.222,48,axis=S)
  for a,c in [(-45.88,-27.32),(-26.52,-1.23),(-.41,18.2),(18.96,40.41)]:
   P(-5.24,(a+c)/2,W-1.63,1.27,(c-a)/2,.46,34,.45,.092,9,axis=S)
   P(-5.98,(a+c)/2,W-1.22,.165,(c-a)/2-.81,.15,17,.14,.039,axis=S)
   n=int((c-a)/1.47)
   for j in range(n):
    y=a+1.11+j*(c-a-2.22)/(n-1)
    P(-4.94,y,W-1.22,.339,.497,.216,28 if (j+self.n)%7 not in (0,1) else 3,.17,.056,9,axis=S)
  for y in (-34.,-10.,14.,37.):
   P(-2.65,y,W+1.03,.75,.18,.142,9,.139,.036,axis=S)
  # The upper inset observation deck.
  P(-13.56,-2.5,25.1,1.49,20.6,1.99,34,.611,.16,9,axis=S)
  for j in range(10):
   y=-20.46+3.794*j
   P(-13.56,y,26.98,.811,1.47,.249,27,.261,.072,48,axis=S)
   if j%3:P(-13.46,y,27.2,.145,.784,.147,6,.083,.03,axis=S)
  for a,c in [(-38,-28.08),(-26.81,-6.1),(-5.93,6.9),(7.11,21.37),(21.56,34.42)]:
   P(d*(W-7.97),(a+c)/2,12.04,3.86,(c-a)/2,1.92,50 if a<0 else 45,.72,.132,9)
  P(d*(W-7.97),-31.61,13.9,3.61,1.84,.191,53,.433,.061,9)
 def cassette(self,d):
  W=self.beam;S=self.side(d);P=self.panel
  # Inset racks in a deep reveal between the upper belt and the lower sill.
  P(6.57,9.62,W-11,7.66,42.7,4.43,9,1.47,.29,25,axis=S)
  P(13.04,8.2,W-9,1.67,43.71,7.53,48,1.07,.23,9,axis=S)
  P(6.43,6.13,W-7.47,5.32,17.71,2.3,34,1.14,.244,9,axis=S)
  for k in (-1,1):
   P(6.37+k*2.22,6.54,W-5.41,1.27,15.33,1.07,27,.727,.187,9,axis=S)
   for j in range(5):
    P(6.37+k*2.22,-5.51+5.94*j,W-4.47,.71,2.71,.23,6 if j not in (0,4) else 44,.35,.066,21,axis=S)
  for a,c in [(-31.87,-13.11),(25.,47.81)]:
   P(6.02,(a+c)/2,W-7.21,5.97,(c-a)/2,5.07,25,1.33,.316,9,axis=S)
   P(6.02,(a+c)/2,W-2.25,5.32,(c-a)/2-.71,.389,34,.93,.129,47,axis=S)
   n=3 if a>0 else 2
   for j in range(n):
    w=(c-a-2.37)/n;y=a+1.19+w*(j+.5)
    P(6.17,y,W-1.92,4.74,w*.453,.441,48 if a>0 else 50,.55,.106,9,axis=S)
    P(6.11,y,W-1.56,3.63,w*.334,.221,9,.48,.073,axis=S)
    for h in range(6):
     P(3.26+1.13*h,y,W-1.39,.276,w*.282,.189,45 if a<0 else 47,.174,.055,9,axis=S)
  P(1.27,-21.51,W-1.89,.461,6.86,.53,53,.19,.081,9,axis=S)
 def rotor(self,d):
  W=self.beam;cy=self.bay;cz=-7.79;R=11.42 if self.alt else 10.71
  def xyz(x,r,t):return (d*x,cy+cos(t)*r,cz+sin(t)*r*d)
  def drum(profile,slots,n=88):
   for j,(x,r) in enumerate(profile):
    now=[self.vertex(xyz(x,r,tau*k/n)) for k in range(n)]
    if j:
     for k in range(n):self.face([last[k-1],last[k],now[k],now[k-1]],slots[j-1])
    else:first=now
    last=now
   self.face(first[::-1],9);self.face(last,slots[-1])
  drum([(W-15,R*.77),(W-7,R*.84),(W-6,R*.968),(W+1,R),(W+2.47,R*.934),(W+2.54,R*.84),(W+2.21,R*.807),(W-.93,R*.752),(W-1,R*.1)],[9,25,45,51,47,9,25,34,9])
  drum([(W-2.4,R*.227),(W+1.16,R*.292),(W+1.77,R*.24),(W+1.9,R*.169)],[9,3,53,25])
  for k in range(32):
   t=k*tau/32
   self.shell([[xyz(x,r*R,a+t) for r,a in [(.19,0),(.785,.137),(.786,.23),(.19,.083)]] for x in (W-1.7,W+.38)],47 if k%4 else 44,9)
 def pontoon(self,d):
  W=self.beam;B=self.spine;P=self.panel
  B([(t,d*x,z,w,h) for t,x,z,w,h in [(-69,17,-9.31,6.41,2.92),(-55,18.1,-13.1,10.6,5.71),(-34,19.8,-15.21,12.6,6.38),(24,19.8,-15.21,12.6,6.38),(44.,18.,-13.64,11.61,5.06),(62,14.7,-10.49,7.8,3.75)]],45,.72,48)
  S=self.side(d)
  P(16.79,-4.52,30.52,2.03,28.95,1.83,34,.88,.167,25,axis=S)
  for j in range(33):
   t=-31.42+1.67*j
   P(16.74,t,32.19,1.591,.472,.42,3 if j%11<10 else 9,.18,.084,9,axis=S)
 def bow(self):
  N=self.nose;P=self.panel;B=self.spine
  for d in (-1,1):
   # A pair of angular bow cheeks with an inward-stepped lower edge.
   B([(t,d*x,z,w,h) for t,x,z,w,h in [(40,26.31,-5.13,9.4,6.41),(51,29.13,-5.32,10.44,8.36),(64.81,26.69,-4.52,10.24,8.31),(N-3.5,22.31,-4.12,9.37,7.87),(N+1.21,20.64,-3.28,7.49,6.28)]],45,.71,48)
   def fore(x,z,h):return (x,N+h,-z)
   P(d*20.61,3.42,.935,6.37,4.95,.581,9,2.32,.139,47,axis=fore)
   P(d*20.61,3.42,1.36,5.91,4.45,.42,25,2.1,.103,9,axis=fore)
   for k in range(4):
    P(d*20.64,1.07+1.54*k,1.669,4.18,.429,.25,53,.297,.06,9,axis=fore)
  P(0,2.47,-.41,12.81,4.93,.73,9,1.78,.18,47,axis=fore)
  P(0,2.47,.139,12.11,4.35,.39,34,1.27,.117,9,axis=fore)
  for i in range(13):
   P(-10.81+i*1.81,2.57,.42,.463,3.62,.38,45,.297,.086,9,axis=fore)
 def build(self):
  self.cut();self.body();self.finish()
for hi in (19,20):Meridian(hi).build()
s['修订说明']='三体舰队 · 预警舰分层底盘与舷侧机组。'
# end HA
