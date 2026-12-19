picks=[20,121,220]
class ArrayHull(Harbour):
 def cut(self):
  super().cut()
  # Remove both original tubular drive assemblies. Keep the mast and dish.
  drop=[]
  for vv,a,c in gparts(self):
   if c[1]<-53:drop.extend(vv);continue
   for v in vv:
    x,y,z=v.co
    if a[2]<20:
     v.co=(x*1.14,y-4,z+max(0,min(1,(z-10)/12))*10.9)
    else:v.co=(1.87*x,1.87*y-6.4,33.1+(z-23)*1.14)
  bmesh.ops.delete(self.bm,geom=drop,context='VERTS')
  self.o.vertex_groups[0].name='双扁口尾舱 · 主船体与雷达座'
  self.slots=[]
  for suf in ('尾缘内壁','尾缘光带'):
   mat=next(m for m in vessels[7].data.materials if m.name.endswith(suf))
   if suf=='尾缘光带':
    mat=mat.copy();mat.name='三体舰队 · %02d 双推进辉光'%self.n
    nt=mat.node_tree
    ramp=bs(mat)['Emission Color'].links[0].from_node
    tx=nt.nodes.new('ShaderNodeTexCoord');tx.location=(-1220,100)
    dot=nt.nodes.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';dot.inputs[1].default_value=(0,0,.421);dot.location=(-974,100)
    add=nt.nodes.new('ShaderNodeMath');add.operation='ADD';add.inputs[1].default_value=3.44*.421;add.location=(-768,100)
    sq=nt.nodes.new('ShaderNodeMath');sq.operation='MULTIPLY';sq.location=(-562,100)
    ln=nt.links.new;ln(tx.outputs['Object'],dot.inputs[0]);ln(dot.outputs['Value'],add.inputs[0])
    for k in (0,1):ln(add.outputs[0],sq.inputs[k])
    ln(sq.outputs[0],ramp.inputs[0])
   self.slots.append(len(self.o.data.materials));self.o.data.materials.append(mat)
 def stencil(self,d):
  S=self.side(d);W=self.beam
  def ink(y,z,wy,wz,mat):
   self.panel(-d*z,y,W-1.68,wz,wy,.158,mat,.051,.031,axis=S)
  for j,ch in enumerate(str(self.n)):
   for part in ('abdeg' if ch=='2' else 'abcdef' if ch=='0' else 'bc'):
    y,z,wy,wz=dict(a=(0,2.41,1.47,.241),b=(1.43,1.23,.255,1.08),c=(1.43,-1.23,.255,1.08),d=(0,-2.41,1.47,.241),e=(-1.43,-1.23,.255,1.08),f=(-1.43,1.23,.255,1.08),g=(0,0,1.47,.217))[part]
    ink(-22.55+d*((y if ch!='1' else -.4)+j*4.53+.57),z-6.42,wy,wz,17)
  for k in range(3):
   a=k*tau/3;pts=[]
   for u,v in [(0,2.82),(-1.37,.88),(-.51,.88),(0,1.46),(.51,.88),(1.37,.88)]:
    y=-22.55+d*(-4.45+u*cos(a)-v*sin(a));z=-6.42+u*sin(a)+v*cos(a)
    pts.append((y,z))
   self.shell([[(d*x,y,z) for y,z in pts] for x in (W-1.68,W-1.52)],17)
  self.strut((d*(W-1.68),-22.55-d*4.45,-6.42),(d*(W-1.2),-22.55-d*4.45,-6.42),.54,16,12)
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
    P(6.42,-22.55,W-1.946,4.23,8.64,.302,48,.77,.087,9,axis=S)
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
  # Paired recessed exhausts. Project the 08 stern's swept profile onto two independent housings.
  W=self.beam;P=self.panel;S=self.side(d);cold,hot=self.slots
  x0=16.45;z0=-3.44
  half=[(0,.8),(.435,.94),(.843,1),(.927,.974),(.981,.63),(1,.36),(1,.12),(.994,-.25),(.97,-.47),(.935,-.82),(.873,-.98),(.683,-1),(.39,-.88),(0,-.706)]
  curve=half+[(-x,z) for x,z in half[-2:0:-1]]
  def loop(y,w,h,k,cx=x0,cz=z0):
   return [self.vertex((d*cx+u*w,y-k*abs(u),cz+v*h)) for u,v in curve]
  last=loop(-85.15,10.11,1.78,.0)
  self.face(last[::-1],hot)
  for y,w,h,k,slot in [(-86.83,10.69,2.21,.49,cold),(-86.94,10.78,2.73,.55,9),(-87.16,10.98,2.94,.6,cold),(-87.37,11.06,3.14,.64,3),(-89.41,11.4,3.64,.84,34),(-89.7,11.69,3.89,.87,9),(-89.91,11.85,4.17,.88,21),(-90.11,12.18,4.4,.89,25),(-91.14,12.51,4.71,1.04,48),(-91.41,12.8,4.99,1.12,51),(-91.6,13.11,5.32,1.19,9),(-91.51,13.58,5.71,1.23,25),(-91.31,14.82,7.27,1.31,48),(-90.97,15.14,7.76,1.35,51),(-88.18,15.28,8.12,1.39,47),(-87.99,15.05,7.94,1.38,9),(-87.56,15.09,7.99,1.38,9),(-87.22,15.39,8.22,1.39,51),(-78,15.85,9.11,1.,50),(-64,16.,10.46,.32,48),(-50,15.73,9.55,.0,25)]:
   cur=loop(y,w,h,k,x0+max(0,y+78)*.19)
   for i in range(len(cur)):self.face((last[i-1],last[i],cur[i],cur[i-1]),slot)
   last=cur
  self.face(last,9)
  # Swept fairing covers the join into the flank.
  self.spine([(y,d*x,z,w,h) for y,x,z,w,h in [(-87.4,27.71,-4.12,3.81,5.28),(-78,28.35,-4.18,4.22,6.1),(-62,30.77,-5.41,6.47,7.62),(-49.31,W-8.21,-6.21,6.66,7.52),(-34.1,W-8.07,-6.5,6.71,7.65),(-29,W-9.2,-6.5,4.,5.93)]],48,.67,9)
  for a,b,x0,x1,m in [(-85.9,-78.33,31.7,32.54,50),(-78.12,-62.34,32.56,37.14,45),(-62.09,-49.6,37.21,W-1.61,50),(-49.29,-45.2,W-1.56,W-1.5,53),(-44.97,-43.28,W-1.5,W-1.46,52),(-43.07,-33.81,W-1.46,W-1.39,50)]:
   def tilt(u,t,h):return (d*(x0+(x1-x0)*(t-a)/(b-a)+h),t,-d*u+(-4.55-.026*(t+86)))
   P(0,(a+b)/2,-.68,3.21,(b-a)/2,.92,m,.52,.109,9,axis=tilt)
   if b-a>10:
    P(d*.61,(a+b)/2,.167,1.34,(b-a)/2-1.14,.217,9,.45,.064,47,axis=tilt)
    for j in range(5):
     P(d*.62,a+2.3+(b-a-4.6)*j/4,.33,.89,.33,.19,47,.2,.06,9,axis=tilt)
 def body(self):
  Meridian.body(self)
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
    P(-d*17.85,y+1.1,27.29,1.31,2.74,.78,47,.62,.119,9,axis=S)
   # Deck-to-waist infill and joint covers.
   S=self.side(d)
   for k in range(12):
    y=-35.14+6.21*k
    P(-d*7.22,y,W-.15,.654,2.99,.239,48 if k%3 else 47,.264,.067,9,axis=S)
   P(d*25.21,55.8,8.5,3.96,5.48,1.344,9,.88,.113,47)
   P(d*25.21,55.8,9.77,3.68,5.21,.253,45,.763,.079,9)
   # Break up the smooth front shelf.
   P(d*12.46,64.61,7.7,11.67,4.92,1.32,25,1.44,.208,9)
   P(d*12.46,64.61,8.91,11.28,4.55,.294,50,1.31,.081,9)
   P(d*19.64,65.12,9.12,2.31,3.66,.168,53,.531,.038,9)
  P=self.panel;B=self.spine
  # Bridge the hub and deck with splayed structural knees.
  B([(-39,0,17,8,3),(-28,0,22,16,9),(-22,0,24,20,10.78),(14,0,24,20,10.78),(24,0,22,16,9),(31,0,17,8,3)],9,.72,48)
  for d in (-1,1):
   for k in (-1,1):
    y=33.72*k
    seq=[(y+t*k,d*x,z,w,h) for t,x,z,w,h in [(-17,17.67,25.57,7.51,9.63),(-11,18.45,25.23,8.11,10.17),(-5,20.66,24.13,7.34,10.78),(1.,21.11,21.45,6.76,7.12),(7.5,21.46,17.66,6.11,4.55)]]
    B(sorted(seq),48,.58,9)
    for t in (-12,-9,-6):
     P(-d*27.1,y+t*k,25.24,2.47,.814,2.27,47,.543,.156,9,axis=self.side(d))
   def underside(a,t,h):return (-a,t,-h)
   P(d*4.77,-1,16.32,3.25,32.41,1.32,48,1.24,.22,9,axis=underside)
   for j in range(6):
    P(d*4.77,-27.32+10.38*j,17.4,2.74,4.96,.54,47 if j%3 else 25,.78,.141,9,axis=underside)
    P(d*4.77,-28.16+10.38*j,17.89,.52,3.17,.18,51,.217,.053,9,axis=underside)
for hi in (19,20):ArrayHull(hi).build()
s['修订说明']='三体舰队 · 预警舰超宽雷达与后向双扁口推进舱。'
# end HC
