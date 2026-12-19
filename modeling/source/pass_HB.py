picks=[121,220,21]
class Harbour(Meridian):
 def cut(self):
  bmesh.ops.delete(self.bm,geom=[v for v in self.bm.verts if self.zone in v[self.layer]],context='VERTS')
 def stencil(self,d):
  S=self.side(d);W=self.beam
  def ink(y,z,wy,wz,mat):
   self.panel(-d*z,y,W-1.37,wz,wy,.158,mat,.051,.031,axis=S)
  for j,ch in enumerate(str(self.n)):
   for part in ('abdeg' if ch=='2' else 'abcdef' if ch=='0' else 'bc'):
    y,z,wy,wz=dict(a=(0,2.41,1.47,.241),b=(1.43,1.23,.255,1.08),c=(1.43,-1.23,.255,1.08),d=(0,-2.41,1.47,.241),e=(-1.43,-1.23,.255,1.08),f=(-1.43,1.23,.255,1.08),g=(0,0,1.47,.217))[part]
    ink(-22.55+d*((y if ch!='1' else -.4)+j*4.53+.57),z-6.42,wy,wz,17)
  for k in range(3):
   a=k*tau/3;pts=[]
   for u,v in [(0,2.82),(-1.37,.88),(-.51,.88),(0,1.46),(.51,.88),(1.37,.88)]:
    y=-22.55+d*(-4.45+u*cos(a)-v*sin(a));z=-6.42+u*sin(a)+v*cos(a)
    pts.append((y,z))
   self.shell([[(d*x,y,z) for y,z in pts] for x in (W-1.37,W-1.21)],17)
  self.strut((d*(W-1.37),-22.55-d*4.45,-6.42),(d*(W-1.2),-22.55-d*4.45,-6.42),.54,16,12)
 def promenade(self,d):
  W=self.beam;S=self.side(d)
  def P(u,*args,**kw):self.panel(d*u if 'axis' in kw else u,*args,**kw)
  # Shadow box set behind the deck overhang.
  P(-5.17,-.9,W-10,2.76,48.91,8.65,9,1.41,.222,48,axis=S)
  for a,c in [(-45.88,-27.32),(-26.52,-1.23),(-.41,18.2),(18.96,40.41)]:
   P(-5.24,(a+c)/2,W-1.63,1.27,(c-a)/2,.46,34,.45,.092,9,axis=S)
   P(-5.98,(a+c)/2,W-1.22,.165,(c-a)/2-.81,.15,17,.14,.039,axis=S)
   n=int((c-a)/1.47)
   for j in range(n):
    y=a+1.11+j*(c-a-2.22)/(n-1)
    P(-5.25,y,W-1.22,.222,.423,.164,28 if (j+self.n)%7 not in (0,1) else 3,.17,.056,9,axis=S)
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
  W=self.beam;S=self.side(d)
  def P(u,*args,**kw):self.panel(d*u if 'axis' in kw else u,*args,**kw)
  # Inset racks in a deep reveal between the upper belt and the lower sill.
  P(6.57,9.62,W-11,7.66,42.7,4.43,9,1.47,.29,25,axis=S)
  P(13.04,8.2,W-9,1.67,43.71,7.53,48,1.07,.23,9,axis=S)
  P(6.43,6.13,W-7.47,5.32,17.71,2.3,34,1.14,.244,9,axis=S)
  for k in (-1,1):
   P(6.37+k*2.22,6.54,W-5.41,1.27,15.33,1.07,27,.727,.187,9,axis=S)
   for j in range(5):
    P(6.37+k*2.22,-5.51+5.94*j,W-4.47,.43,2.71,.23,27 if j not in (0,4) else 48,.35,.066,21,axis=S)
    if j in (1,2,3):
     for l in range(3):
      P(6.32+k*2.22,-7.23+5.94*j+1.71*l,W-4.286,.219,.654,.138,6 if (j+l+k)%3 else 28,.08,.032,9,axis=S)
  for t in (-10.8,23.1):
   P(6.62,t,W-6.73,5.9,.74,4.6,25,.393,.105,9,axis=S)
   P(6.67,t,W-2.26,4.84,.432,.32,3,.24,.06,9,axis=S)
  for a,c in [(-31.87,-13.11),(25.,47.81)]:
   P(6.02,(a+c)/2,W-7.21,5.97,(c-a)/2,5.07,25,1.33,.316,9,axis=S)
   P(6.02,(a+c)/2,W-2.25,5.32,(c-a)/2-.71,.389,34,.93,.129,47,axis=S)
   if a<0:
    P(6.42,-22.55,W-1.946,4.23,8.64,.614,47,.77,.087,9,axis=S)
    self.stencil(d)
    continue
   n=3
   for j in range(n):
    w=(c-a-2.37)/n;y=a+1.19+w*(j+.5)
    P(6.17,y,W-1.92,4.74,w*.453,.441,48 if a>0 else 50,.55,.106,9,axis=S)
    P(6.11,y,W-1.56,3.63,w*.334,.221,9,.48,.073,axis=S)
    for h in range(10 if j!=1 else 2):
     P(2.87+.727*h,y,W-1.39,.156,w*.28,.142,47 if j!=1 else 3,.174,.055,9,axis=S)
  P(1.27,-21.51,W-2.43,.461,6.86,.77,53,.19,.081,9,axis=S)
 def rotor(self,d):
  W=self.beam;cy=self.bay;cz=-7.79;R=9.89 if self.alt else 9.42
  def xyz(x,r,t):return (d*x,cy+cos(t)*r,cz+sin(t)*r*d)
  def drum(profile,slots,n=88):
   for j,(x,r) in enumerate(profile):
    now=[self.vertex(xyz(x,r,tau*k/n)) for k in range(n)]
    if j:
     for k in range(n):self.face([last[k-1],last[k],now[k],now[k-1]],slots[j-1])
    else:first=now
    last=now
   self.face(first[::-1],9);self.face(last,slots[-1])
  drum([(W-15,R*.77),(W-7,R*.84),(W-6,R*.968),(W+1,R),(W+2.47,R*.934),(W+2.54,R*.84),(W+2.21,R*.807),(W-.93,R*.752),(W-1,R*.1)],[9,25,48,50,9,21,25,34,9])
  drum([(W-2.4,R*.227),(W+1.16,R*.292),(W+1.77,R*.24),(W+1.9,R*.169)],[9,3,53,25])
  for k in range(32):
   t=k*tau/32
   self.shell([[xyz(x,r*R,a+t) for r,a in [(.19,0),(.785,.137),(.786,.23),(.19,.083)]] for x in (W-1.7,W+.38)],25 if k%4 else 47,9)
 def pontoon(self,d):
  W=self.beam;B=self.spine
  def P(u,*args,**kw):self.panel(d*u if 'axis' in kw else u,*args,**kw)
  B([(t,d*x,z,w,h) for t,x,z,w,h in [(-69,17,-9.31,6.41,2.92),(-55,18.1,-13.1,10.6,5.71),(-34,19.8,-15.21,12.6,6.38),(24,19.8,-15.21,12.6,6.38),(44.,18.,-13.64,11.61,5.06),(62,14.7,-10.49,7.8,3.75)]],45,.72,48)
  S=self.side(d)
  P(16.79,-4.52,30.52,2.03,28.95,1.83,34,.88,.167,25,axis=S)
  for j in range(33):
   t=-31.42+1.67*j
   P(16.74,t,32.19,1.591,.472,.42,14 if j%11<10 else 9,.18,.084,9,axis=S)
  # Segmented inspection doors and inset longitudinal cavity, underside.
  def belly(x,y,h):return (-x,y,-h)
  for j,(a,c) in enumerate([(-33.48,-24.51),(-24.17,-5.77),(-5.47,8.14),(8.51,23.43)]):
   mid=(a+c)*.5;half=(c-a)*.5
   P(-d*19.8,mid,21.18,7.71,half,.62,9,1.19,.136,25,axis=belly)
   P(-d*19.8,mid,21.73,7.43,half-.24,.249,45 if j not in (0,3) else 48,1.11,.079,9,axis=belly)
   P(-d*15.66,mid,21.917,.52,half-1.32,.164,25,.24,.055,9,axis=belly)
   for k in (-1,1):
    P(-d*25.4,mid+k*(half-1.56),21.91,.77,.33,.15,9,.19,.051,axis=belly)
  P(-d*19.8,15.12,21.917,5.32,1.43,.148,53,.432,.046,9,axis=belly)
 def bow(self):
  N=self.nose;P=self.panel
  # The forward cheeks return into a recessed central face.
  for d in (-1,1):
   rows=[]
   for t,x,z,w,h in [(40,26.31,-5.13,9.4,6.41),(51,29.13,-5.32,10.44,8.36),(58.46,28.5,-4.9,10.5,8.55),(64.81,26.69,-4.52,10.24,8.31),(N-3.5,22.31,-4.12,9.37,7.87),(N+.84,20.78,-3.33,7.55,6.46),(N+1.21,20.64,-3.28,7.49,6.28)]:
    q=[(0,1),(.51,1),(.81,.84),(.954,.61),(1,.48),(1,-.53),(.936,-.72),(.718,-.952),(.54,-1),(-.62,-1),(-.99,-.66),(-.99,.49),(-.71,1)]
    row=[(d*(x+u*w),t,z+h*v) for u,v in q]
    rows.append(row if d==1 else row[::-1])
   slots=[9,48,45,9,47,9,45,48,9,25,9,25,9]
   self.skin(rows,slots if d==1 else slots[:-1][::-1]+slots[-1:],25)
   def fore(x,z,h):return (x,N+h,-z)
   P(d*20.61,3.42,.935,6.37,4.95,.581,9,2.32,.139,47,axis=fore)
   P(d*20.61,3.42,1.36,5.91,4.45,.42,48,2.1,.103,9,axis=fore)
   for k in range(7):
    P(d*20.64,.66+.926*k,1.669,4.18,.218,.187,53 if k in (1,2,3,4,5) else 9,.117,.059,9,axis=fore)
   # Side access panels inset into the sloped forward quarter.
   for ya,yb,xa,xb in [(51.11,58.34,39.57,39.01),(58.69,64.56,38.99,36.98),(65.11,N-3.63,36.75,31.78)]:
    def cheek(a,y,h):return (d*(xa+(y-ya)*(xb-xa)/(yb-ya)+h),y,-d*a)
    P(d*4.55,(ya+yb)/2,-.462,3.47,(yb-ya)/2,.621,9,.715,.128,25,axis=cheek)
    P(d*4.55,(ya+yb)/2,.071,3.18,(yb-ya)/2-.241,.257,45 if ya<65 else 48,.617,.088,9,axis=cheek)
    for k in (-1,1):
     P(d*6.83,(ya+yb)/2+k*1.41,.26,.221,.538,.131,25,.147,.037,9,axis=cheek)
  P(0,2.47,-.41,12.81,4.93,.73,9,1.78,.18,47,axis=fore)
  P(0,2.47,.139,12.11,4.35,.39,34,1.27,.117,9,axis=fore)
  for i in range(21):
   P(-10.81+i*1.081,2.57,.42,.257,3.62,.38,48,.169,.066,9,axis=fore)
  P(0,-4.65,-.623,14.91,1.62,.83,9,.64,.17,25,axis=fore)
  for d in (-1,1):
   P(d*7.11,-4.56,.117,6.79,1.082,.26,27,.473,.091,9,axis=fore)
   for j in range(7):
    P(d*(1.74+1.73*j),-4.32,.32,.56,.196,.167,28 if j%4 else 3,.121,.046,9,axis=fore)
 def body(self):
  super().body()
  P=self.panel;B=self.spine;W=self.beam
  # A lower dorsal silhouette leaves room for four actual load-bearing pylons.
  for v in self.bm.verts:
   if self.zone not in v[self.layer]:continue
   x,y,z=v.co
   if z>0:
    v.co.z=z*(.785+.215*max(0,min(1,(-y-65)/16)))
  for d in (-1,1):
   for k in (-1,1):
    y=33.72*k
    P(d*21.13,y,10.71,7.33,9.8,3.63,9,2.11,.27,48)
    B([(y+t,d*x,z,w,h) for t,x,z,w,h in [(-8.9,20.,14.13,5.91,1.34),(-5.28,20.62,16.62,6.49,4.24),(-2.3,21.91,17.8,5.97,5.36),(5.43,22.11,17.84,5.78,5.31),(8.91,21.61,15.19,5.67,3.32)]],48,.42,9)
    P(d*22.01,y+1.22,21.53,5.46,5.42,1.48,25,1.01,.211,9)
    S=self.side(d)
    P(-d*17.85,y+1.1,27.29,2.21,3.34,1.0,53,.62,.119,9,axis=S)
   # Deck-to-waist infill and joint covers.
   S=self.side(d)
   for k in range(12):
    y=-35.14+6.21*k
    P(-d*7.22,y,W-.15,.654,2.99,.239,48 if k%3 else 47,.264,.067,9,axis=S)
   for k in (-1,1):
    P(d*25.21,55.8,8.5,3.96,5.48,1.344,9,.88,.113,47)
    P(d*25.21,55.8,9.77,3.68,5.21,.253,45,.763,.079,9)
   # Break up the smooth front shelf.
   P(d*12.46,64.61,7.7,11.67,4.92,1.32,25,1.44,.208,9)
   P(d*12.46,64.61,8.91,11.28,4.55,.294,50,1.31,.081,9)
   P(d*19.64,65.12,9.12,2.31,3.66,.168,53,.531,.038,9)
for hi in (19,20):Harbour(hi).build()
# end HB
