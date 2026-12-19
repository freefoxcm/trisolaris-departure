from plates import *
class Vessel(Ship):
 def dock(self,F,w,h):
  # A cut-back internal service bay. Lit inner pressure door, padded hose,
  # rails, a maintenance case, one half-open exterior shutter.
  P=self.panel
  P(0,0,-1.32,w,h,1.76,'dark',.62,.17,'pipe',F)
  P(0,0,.36,w-.46,h-.45,.26,'gap',.46,.08,None,F)
  for d in [-1,1]:
   P(0,d*(h-.43),.28,w,.45,2.45,'slate',.26,.106,'edge',F)
   P(d*(w-.5),0,.25,.49,h-.69,2.58,'alloy',.226,.076,'pipe',F)
  P(-.12*w,0,.49,1.45,h*.71,.46,'pipe',.32,.08,'edge',F)
  P(-.12*w,0,.86,1.29,h*.61,.236,'dark',.18,.069,None,F)
  self.slot(F,-.12*w,.54,1.083,.93,.216,'warm')
  door=w*(.46 if self.t else .26)
  P(w-door-.7,0,2.44,door,h-.82,.467,'dust',.28,.067,'edge',F)
  for j in range(4):
   P(w-door-.7,-h*.46+.58*j,2.871,door*.72,.092,.12,'slate',.051,.03,None,F)
  for j in range(2):
   P(-w*.54+j*.97,-h+1.37,.54,.441,.622,1.52,'oxide' if j else 'tarnish',.066,.057,'edge',F)
  self.pipe([F(-w+.81,h-.94,.89),F(-w+1.47,h-1.31,1.2),F(-w+1.66,.38,1.72),F(-w+2.21,-.41,1.92),F(-w+2.51,-h+.819,1.93)],.109,'ochre')
  for x in [-.85,-.55,-.25,.05]:
   self.tube(F(x*w,-h+.55,2.37),F(x*w,-h+1.37,2.37),.053,'edge',8)
  self.tube(F(-w*.85,-h+1.37,2.37),F(w*.05,-h+1.37,2.37),.06,'ochre')
  P(-.28*w,h-.897,.97,.45*w,.15,1.27,'warm',.072,.05,None,F)
 def windows(self,F,x,y,z,w,n,c='warm'):
  P=self.panel
  P(x,y,z-.19,w,.678,.35,'gap',.37,.061,'edge',F)
  for j in range(n):
   P(x+(j-(n-1)/2)*1.86*w/n,y,z+.135,.694*w/n,.27,.082,c if self.U(0,1)>.27 else 'glass',.076,.019,None,F)
 def alpha(self):
  P=self.panel;B=self.spine;t=self.t
  for d in [-1,1]:
   self.nozzle(35*d,-104-3*t,0,6.94)
   self.nozzle(10*d,-97,-1,6.51)
   F=frame((d*10,-97,0),X,Z,-Y)
   P(0,0,-1.6,8.14,8.93,1.88,'cobalt',3.9,.25,'pipe',F)
   self.windows(F,0,7.43,.24,3.77,7,'amber')
   self.grille(F,0,-8.31,.26,3.87,.69,3)
   for u in [-1,1]:
    self.tube(F(7.25*u,-4.22,.21),F(7.25*u,4.1,.21),.44,'pipe')
   self.nozzle(23*d,-85,-5,2.51)
   self.batch(('左' if d==-1 else '右')+' · 分段肩甲与内凹船坞')
   B([(y,d*x,z,w,h) for y,x,z,w,h in [(-19,33,0,9,8),(-7,32,0,9,7.6),(-4,31,0,7,5.61),(-2,30,0,6,4.17)]],'dark')
   F=frame((d*31,-2.18,.18),X,Z,Y)
   P(0,0,-.51,5.82,3.99,.81,'graphite',1.72,.18,'pipe',F)
   for x in (-4.27,4.27):
    P(x,0,.24,.854,1.91,.454,'cobalt',.423,.112,'pipe',F)
    for n in [-1,0,1]:
     self.slot(F,x,n*1.01,.642,.49,.36,'warm' if n!=1 else 'honey')
     P(x,n*1.01+.411,.621,.628,.141,.52,'patina',.094,.058,'edge',F)
   self.grille(F,0,0,.31,2.31,1.77,7)
   for j,yy in enumerate([-80,-56,-28]):
    x=d*(34.46+.15*j)
    B([(q,x,1,ww,h) for q,ww,h in [(yy-2.34,14.2,11.33),(yy-2.11,15.35,12.75),(yy-.2,15.4,12.86),(yy+.74,15.15,12.61)]],'slate' if j!=1 else 'graphite','alloy',.8)
    for dx in [-6,6]:P(x+dx,yy-.8,13.79,1.23,.555,.183,'tarnish',.22,.061)
   for a in [-1,1]:
    for j in range(3):
     x=d*(23+j*.71)
     self.pipe([(x,-87,9.1*a),(x,-80,12.41*a),(x,-45,13.41*a),(x,-31,12.74*a),(x,-13,8*a)],.26,'tarnish' if j==2 else 'pipe')
   # inset waist between the cheek and the dark back of the mandibles
   self.dock(frame((d*28.41,10,3.32),Y,Z,d*X),7.68,3.28)
   self.windows(frame((d*23,29,1.44),Y,Z,d*X),0,0,0,6.47,9)
   for k in range(2):
    def rim(x,y,z):return (d*(7.6-.041*(y-62)+x),y,6.11-.081*(y-62)+z)
    for a,c in [(45,62.3),(63,79),(79.6,93.4),(94.08,104)]:
     P((k-.5)*3.2,(a+c)/2,-1.21,.8,(c-a)*.5,1.58,'dark',.48,.116,'edge',rim)
     if k:
      for side in (-1,1):
       P(1.6+side*.56,(a+c)/2,.236,.238,(c-a)*.5-.28,.54,'bronze' if side==1 else 'pipe',.141,.073,'dark',rim)
      for j in range(3):
       h=(c-a)/6
       P(1.6,a+h*(2*j+1),.31,.32,h-.29,.127,'honey',.11,.028,None,rim)
       P(1.6,a+h*(2*j+1),.41,.138,h-.36,.118,'amber' if j!=1 else 'honey',.119,.024,None,rim)
     else:
      for j in range(7):
       P(-1.6,a+(c-a)*(j+.5)/7,.311,.546,.39,.104,'patina' if j%3 else 'alloy',.127,.026,None,rim)
   for u in [-1,1]:
    for l in range(2):
     def flank(x,y,z):
      return (d*(34+u*(9.1-.042*(y+52))+x),y,12.54-.026*(y+52)+z+.82*t)
     P(0,-42-21*l,-1.92,.97,9.95,2.43,'graphite',.339,.127,'pipe',flank)
     self.tube(flank(0,-51-21*l,.481),flank(0,-33-21*l,.481),.263,'tarnish' if l==0 else 'cobalt')
     for m in range(7):
      P(0,-50.34+2.81*m-21*l,.311,.64,.18,.61,'pipe' if m%4 else 'patina',.127,.054,'edge',flank)
   for y in [-58,-51,-44,-23,-17]:
    P(32*d,y,10.7,3.56,2.14,2.39,'dark',.829,.211,'pipe')
    for j in [-1,0,1]:
     P(32*d+j*1.86,y,12.94,.784,1.68,.671,'cobalt',.427,.169,'edge')
     for k in range(5):
      P(32*d+j*1.86,y-1.01+k*.54,13.52,.637,.15,.184,'patina' if k%3 else 'pipe',.082,.037)
  self.nightshift()
  self.backbone()
  self.batch('琥珀舷窗与上层甲板')
  B([(-36,0,18,10,2.61),(-24,0,20,10,3.13),(-5,0,19,10.3,3.08),(6,0,18,8.6,2.89)],'graphite','alloy')
  # Raked, translucent canopy with steel mullions
  B([(2,0,16,8.57,2.71),(12,0,17,8.4,4.04),(23,0,15,7.86,4.33),(37,0,11,6.53,2.74),(39,0,9,5.73,1.87)],'glass','cobalt')
  def wind(u,y,h):return (u,y,20.06-.407*(y-23)+h)
  P(0,29.64,-1.62,6.19,6.57,1.67,'cobalt',.86,.106,'edge',wind)
  for j in range(5):
   P((j-2)*2.29,29.65,-.06,1.074,5.86,.191,'glass',.287,.046,'cinder',wind)
   xx=(j-2)*2.29
   for k,(y,h) in enumerate([(24.89,1.24),(28.21,1.96),(32.07,1.723),(34.84,.878)]):
    P(xx,y,.104,.96,h,.117,'honey' if (j*3+k)%7 not in (2,5) else 'glass',.177,.051,'pipe',wind)
    P(xx,y-h,.125,1.084,.057,.182,'cobalt',.048,.027,'edge',wind)
   for u in (-1,1):
    P(xx+1.044*u,29.65,.082,.059,5.86,.158,'dark',.039,.023,'pipe',wind)
    for k in range(9):P(xx+u*1.052,24.16+k*1.34,.19,.061,.084,.087,'alloy',.038,.014,None,wind)
  for d in [-1,1]:
   self.pipe([(d*5.88,22.98,20.34),(d*5.67,35.63,15.04),(d*4.67,37.73,13.81)],.203,'edge')
   self.windows(frame((d*8.57,16.2,17.4),Y,Z,d*X),0,0,.05,5.49,9,'amber')
   P(d*6.09,29.47,-.33,.488,6.23,.883,'cobalt',.25,.119,'pipe',wind)
   for a in range(7):
    P(d*6.23,24.61+a*1.66,.51,.295,.446,.141,'dark',.073,.031,'edge',wind)
   self.slot(wind,d*5.83,29.68,.15,.16,4.27,'amber')
  P(0,-17.4,21.48,6.12,10.49,1.64,'dark',1.66,.277,'edge')
  self.saddle(0,-19,23.1,4.54)
  self.stamp(maps,0,-10.7,23.113,4.51,self.serial)
  self.grille(maps,0,56,6.011,3.61,5.18,10)
  for d in [-1,1]:
   B([(-80,9*d,12,3.4,2),(-71,8*d,16,3.51,3.6),(-50,8*d,17,3,3.18),(-40,8*d,17,2.48,2.12)],'dark','pipe')
   P(9*d,-61,19.1,2,8.61,1.37,'alloy',1,.166,'edge')
   self.grille(maps,9*d,-61,20.43,1.55,6.49,13)
  self.batch('下层坞口')
  self.dock(frame((0,-41,-16.52),X,Y,-Z),10.75,5.9)
  for j in range(3):self.rim(frame((0,-27,-16.88),X,Y,-Z),(j-1)*8,0,.1,3.69)
 def beta(self):
  P=self.panel;B=self.spine
  for d in (-1,1):
   self.batch(('左' if d<0 else '右')+' · 武器单元')
   self.prism(d)
   self.batch(('左' if d<0 else '右')+' · 舱后检修廊')
   for u in [-1,1]:
    for j in range(3):
     x=43*d+u*(11.17+j*.61)
     self.pipe([(x,-87,4),(x,-86,9),(x,-80,12),(x,-68,13),(x,-40,12),(x-3*d,-28,8)],.283,'pipe' if j else 'tarnish')
   for j,(y,z) in enumerate([(-83,10.5),(-72,12.67),(-51,12.56),(-37,11.2)]):
    for u in (-1,1):
     x=43*d+u*11.76
     P(x,y,z-2.68,1.42,.571,3.49,'cobalt',.461,.129,'pipe')
     for k in range(3):
      self.tube((x+(k-1)*.61,y-.39,z+.042),(x+(k-1)*.61,y+.39,z+.042),.361,'patina' if k==0 else 'pipe',16)
   for u in (-1,1):
    self.tube((43*d+11.76*u,-87,3.31),(43*d+11.76*u,-86,8.51),1.114,'slate',16)
    self.tube((40*d+11.76*u,-28,8.12),(39*d+10.61*u,-26,5.51),1.12,'pipe',16)
   P(42*d,-64,14.61,8.62,12,1.11,'shell',1.49,.19,'edge')
   P(42*d,-66,15.65,7.9,7.12,.374,'slate',.77,.111,'edge')
   self.stamp(frame((42*d,-66,16.016),X,Y,Z),0,0,0,6.76,self.serial)
   for u in [-1,1]:
    for v in [-1,1]:
     x=d*42+u*6.98;y=-66+v*6.28
     P(x,y,15.91,.43,.43,.146,'dark',.14,.049,'pipe')
     self.tube((x,y,16.03),(x,y,16.12),.258,'patina',8)
     for p in range(15):
      P(x+self.U(-.55,.55),y+self.U(-.69,.69),15.98,self.U(.037,.136),self.U(.051,.176),.054,self.C(['pipe','patina','edge','cinder']),.031,.006)
   self.grille(maps,42*d,-54.99,15.697,5.46,1.78,4)
   self.dock(frame((d*42,-23,-.66),X,Z,Y),7.36,4.17)
   self.batch(('左' if d<0 else '右')+' · 开放式肋架')
   # Respect the space visible between the spine and both outriggers.
   self.truss(d)
   self.windows(frame((36*d,48,0),Y,Z,d*X),0,0,.86,9,14)
   def panel(u,v,z):
    return (d*(16.24+u),41+v,18-.022*max(0,v-5)+z)
   P(0,0,-2.11,3.49,12.51,2.93,'slate',.68,.192,'pipe',panel)
   P(0,0,.73,3.12,11.74,.246,'gap',.678,.089,'edge',panel)
   for k in (-1,1):
    P(2.94*k,0,.84,.219,11.44,.363,'pipe',.148,.081,'edge',panel)
   for j in range(21):
    def fin(x,y,z):return panel(x,(j-10)*1.06+y,z+.55*y)
    P(0,0,.853,2.74,.391,.438,'cobalt' if j%4 else 'patina',.14,.071,'pipe',fin)
  self.batch('舰尾 · 主推进器')
  self.engine_room()
  for d in [-1,1]:
   def aft(x,y,z):return (d*(14+x),76+y,15.41-.096*y+z)
   P(0,0,-1.17,1.5,4.87,1.83,'slate',.91,.13,'pipe',aft)
   self.hatch(aft,0,0,.611,1.27,4.37,'dust')
   for k in range(3):P(0,2.37+.42*k,.743,.83,.091,.121,'cobalt' if k else 'oxide',.054,.013,None,aft)
   self.windows(frame((d*32.1,74,0),Y,Z,d*X),0,0,.91,7.94,12,'ice')
  self.batch('舰首 · 驾驶舱与腹部船坞')
  B([(-83,0,0,6,4),(-76,0,1,8.7,6.3),(-61,0,2,9.1,7.43),(-47,0,2,9.56,7.48)],'slate','cobalt',.58)
  for d in [-1,1]:
   B([(-82,5.72*d,1,1.24,2.41),(-77,8.46*d,1.43,1.69,3.19),(-68,9.37*d,1.16,1.33,3.49)],'cobalt','pipe',.521)
  for d in [-1,1]:
   F=frame((0,-83,0),X,Z,-Y)
   P(2.87*d,0,-.572,2.98,2.65,1.23,'slate',1.1,.227,'pipe',F)
   self.windows(F,2.71*d,.13,.613,2.364,4,'warm')
   for k in (-1,1):P(d*2.76,k*1.26,.51,2.81,.355,1.19,'shell',.21,.073,'edge',F)
   def fl(x,y,z):return (x,y,z+13.0+.174*(y+50))
   P(4.1*d,-41,-2,1.2,7.36,2.86,'slate',.57,.108,'pipe',fl)
   for k in range(3):P(4.1*d,-46.94+k*.817,.79,1.041,.221,.173,'oxide' if k!=1 else 'bone',.11,.038,None,fl)
   self.saddle(d*4.67,37,22.23,3.5)
  P(0,-18,16.3,6.18,9.66,2.26,'slate',.82,.16,'pipe')
  self.grille(maps,0,-18,18.54,6,9.51,15)
  self.dock(frame((0,52,-16.38),X,Y,-Z),12.6,5.6)
 def gamma(self):
  P=self.panel;B=self.spine;t=self.t
  self.nozzle(0,-80,2,8.01)
  self.batch('前端舱口 · 分段护颚')
  F=frame((0,94.94+t*5,-6.5),X,Z,Y)
  P(0,0,-.41,4.22,3.2,.88,'dark',1.53,.16,'edge',F)
  self.slot(F,0,0,.5,3.58,.76,'hot')
  for d in [-1,1]:
   self.transition(d)
   self.nozzle(d*14,-59,-4,4.56)
   self.rim(frame((d*19.77,-27,1),Y,Z,d*X),0,0,0,6.3)
   self.dock(frame((d*18,-11,1.4),Y,Z,d*X),6.9,3.13)
   self.batch(('左' if d<0 else '右')+' · 折翼骨架')
   self.hinge(d)
   self.fairings(d)
   for q in [-1,1]:
    self.pipe([(d*11,-54+q*12,11),(d*20,-54+q*12,17.35),(d*35,-54+q*12,19.86),(d*53,-47+q*11,19.7),(d*64,-35+q*9,14),(d*75,-13+q*7,4.56)],.587,'pipe')
   B([(-56,53*d,12,5,4),(-47,53*d,15,6,8),(-39,53*d,16,5.72,8),(-35,53*d,12,3.72,6)],'slate','edge',.68)
   P(53*d,-44,23.1,3,4.84,1.03,'shell',.78,.089,'edge')
   self.stamp(maps,53*d,-44,24.115,3.88,self.serial,'dark')
   self.batch(('左' if d<0 else '右')+' · 低垂翼梢')
   B([(-22,70*d,-4,7,3),(-3,77*d,-6,10,7),(18,80*d,-13,7,7),(42,82*d,-20,5,5),(61+5*t,84*d,-24,3.41,4.11),(66+5*t,84*d,-24,1.74,2.89)],'slate','alloy',.68)
   for sign in [-1,1]:
    path=[(14,80,-6.44),(32,81,-12.33),(53,83,-18.11),(60+5*t,84,-21.06)]
    B([(y,d*(x+sign*1.94),z-1.17,1.04,1.33) for y,x,z in path],'cobalt','slate')
    B([(y+5*t,d*(84+sign*x),z,w,h) for y,x,z,w,h in [(57,1.91,-21.6,1.09,1.55),(59,1.94,-21.31,1.12,1.78),(61,1.82,-21.53,1.09,1.39),(63,1.29,-22.07,.935,1.01),(65,.76,-22.89,.716,.694)]],'slate','pipe',.78)
    B([(y,d*(x+sign*1.94),z-.23,.817,.89) for y,x,z in path],'dark','pipe')
    for u in (-1,1):
     B([(y,d*(x+sign*1.94+u*.58),z+.659,.258,.341) for y,x,z in path],'cobalt','pipe')
    for m in [0,1,2]:
     a,b=V(path[m]),V(path[m+1])
     n=[3,4,2][m]
     for q in range(n):
      left=a.lerp(b,(q+.03)/n)
      right=a.lerp(b,(q+.97)/n)
      def strip(f,o,w,h,mat,edge):
       B([(y,d*(x+sign*1.94+o),z+f,w,h) for y,x,z in (left,right)],mat,edge)
      level=(q+2*m+int(sign)+self.t)%5
      strip(.612,0,.49,.129,'cobalt','alloy')
      strip(.723,0,.292,.174,'glass','pipe')
      if level not in (1,2):
       B([(y,d*(x+sign*1.94),z+.884,.152,.05) for y,x,z in (left.lerp(right,.09),left.lerp(right,.77))],['cold','low','low','blue','low'][level],'glass')
      for side in (-1,1):
       strip(.788,side*.422,.171,.231,'lightwell' if level!=2 else 'cobalt','alloy')
      def ledge(u,v,h):
       y,x,z=left
       return (d*(x+sign*1.94+u),y+v,z+h-.3*v)
      P(0,0,.53,.927,.32,.519,'slate' if q%2 else 'cobalt',.173,.064,'pipe',ledge)
      for o in [-.613,.613]:P(o,0,.933,.134,.151,.157,'alloy',.083,.032,'edge',ledge)
   self.cowl(d)
   outer=[]
   for yy,xx,zz,ww,hh in [(-56,66,3,6.4,6.42),(-55.61,66,3,6.69,6.72),(-50,66,3,8.5,8.31),(-43,66,4,9.8,8.75),(-28,67,2,8,7)]:
    outer.append([(d*(xx+ww*cos(tau*k/96)),yy,zz+hh*sin(tau*k/96)) for k in range(96)])
   self.smooth.update(range(len(self.f),len(self.f)+4*96))
   self.loft(outer,'cobalt',lambda j,k:'pipe' if j==1 else 'ashpaint')
   self.nozzle(66*d,-56,3,5.69)
  self.batch('中轴 · 机库与腹甲')
  self.dock(frame((0,-21,-11.49),X,Y,-Z),9.47,4.71)
  P(0,-26,18.04,6.87,13.44,3.865,'dust',2.1,.26,'edge')
  self.grille(maps,0,-22,21.872,4.87,6.72,12)
  self.saddle(0,-50,21.87,4.53)
  # The narrow gallery is let into the sloping bridge just above the keel.
  H=frame((0,15.94,13.18),X,Z,Y)
  P(0,0,-3.71,5.64,1.14,4.32,'cobalt',.67,.141,'pipe',H)
  self.windows(H,0,0,.58,4.914,12,'warm')
  P(0,.893,-4.62,5.85,.341,5.93,'slate',.258,.121,'pipe',H)
  for k in [-1,1]:
   self.tube(H(5.29*k,-.96,.49),H(5.29*k,1.106,.962),.172,'pipe')
  for d in [-1,1]:
   def ledge(x,y,z):return (d*(5.56+x),y,17.92-.205*y+z)
   P(0,.3,-3.17,1.21,9.04,3.14,'cobalt',.734,.143,'pipe',ledge)
   for n in (-1,1):P(.708*n,.3,-.21,.161,8.71,.395,'slate',.111,.045,'edge',ledge)
   for j in (-5.87,6.17):
    P(0,j,-.32,.99,1.54,.669,'graphite',.37,.12,'pipe',ledge)
    for k in range(3):P(0,j-.86+k*.74,.27,.643,.162,.162,'pipe',.068,.043,'edge',ledge)
   self.tube(ledge(0,-5.71,.12),ledge(0,6.03,.12),.28,'pipe',16)


 def fasten(self,F,w,h,mat,tag,k):
  if min(w,h)<.76:return
  r=self.r;U=self.U;P=self.panel
  def chip(x,y,z,a,c,m):
   self.loft([[F(x+u*a,y+v*c,l) for u,v in [(-1,-.7),(.81,-1),(1,.63),(-.7,1)]] for l in (z-.088,z+.013)],m)
  if r.random()<.59:
   x=(w-.38)*self.C([-1,1]);y=-h+.51
   for j in range(min(6,1+int(h/1.22))):
    yj=y+(2*h-1.02)*(j/max(1,min(5,int(h/1.22))))
    chip(x,yj,.44,.092,.098,'gap')
    chip(x,yj,.456,.042,.047,'pipe')
  if min(w,h)>1.45 and r.random()<.42:
   x=self.C([-1,1])*(w-.69);y=U(-.47,.47)*h
   chip(x,y,.44,.173,.59,'dark' if mat!='dark' else 'dust')
   for q in range(19):
    a=q*tau/19
    chip(x+U(.138,.368)*cos(a),y+U(.46,.94)*sin(a),.448,U(.024,.083),U(.051,.193),self.C(['pipe','patina','tarnish','edge']))
   for j in range(4):
    chip(x,y-.396+j*.227,.455,.071,U(.029,.078),'stencil' if j>0 else 'ochre')
  if r.random()<.78:
   side=self.C([-1,1]);a=U(-.6,.62)*h
   for l in range(r.randint(4,13)):
    chip((w-U(.11,.27))*side,a+U(-.23,.23)*h,.441,U(.018,.064),U(.037,.226),'pipe' if l%4 else 'edge')
  if h>3 and w>2 and r.random()<.3:
   c=self.C([-1,1])
   for j in range(r.randint(2,5)):
    x=U(-.54,.54)*w;y=U(.64,.79)*h*c
    chip(x,y,.44,U(.012,.037),U(.18,.54),'tarnish' if j==0 else 'alloy')
 def truss(self,d):
  P=self.panel
  # Longitudinal boxes are joined by splayed girders with service conduits.
  for side in [-1,1]:
   for j in range(3):
    y=(-68,-57.8,-42.6)[j]
    z=side*(8.54+j*.44)
    for k in [0,1]:
     u=y+2.26*k
     self.pipe([(d*7,u,z*.58),(d*13,u,z),(d*20,u+1.5,z),(d*27,u+3,z*1.19),(d*36,u+3,z*.88)],(1.03,.684,1.19)[j] if k==0 else .43,'pipe' if k else 'slate')
     for n in (13.5,25.61):
      P(n*d,u+(.4 if n<20 else 2.7),z*(1 if n<20 else 1.14)-1,1.27,1.37,2.15,'dark',.39,.119,'edge')
    self.tube((d*12,y,z),(d*27,y+11,z*1.13),.369,'edge')
    self.tube((d*19,y+1,z),(d*19,y+5,-z),.503,'pipe')
    self.pipe([(d*19,y+1,z),(d*21,y-.2,z-.31),(d*24.1,y-.2,z-.31),(d*25.61,y+2.7,z*1.14)],.241,'tarnish')
    self.tube((d*24.66,y+.81,z*1.06),(d*25.61,y+2.7,z*1.14),.514,'slate')
    for t in range(2):
     self.tube((d*8,y+4+t*.59,z*.62),(d*33,y+8+t*.59,z*.96),.211,'tarnish' if not t else 'pipe')
   for x in (13.7,25.6):
    self.tube((d*x,-69.3,side*9.31),(d*x,-37,side*10.59),.36,'pipe')
    for j in range(5):P(d*x,-64+5.6*j,side*(9.38+j*.201)-.49,.61,.36,1.03,'alloy',.25,.079,'pipe')
  for j in range(6+self.t):
   y=(-21,-16.74,-10.26,-5.9,.98,5.83,10.42)[j];x=18+j*2.72;h=7+j*1.09;ww=1.11 if j%3 else 1.88
   def ring(t,g,z):return [(d*(u+g),y+v,z) for u,v in xy(0,0,2.21,ww,.61)]
   profile=[(-h-1,13),(-h+1.28,x-2.1),(-h+3.71,x),(.1,x+1.36),(h-2.21,x),(h+1.73,x-3),(h+1.93,10)]
   self.loft([ring(y,g,z) for z,g in profile],'slate',lambda a,c: 'alloy' if c%2==0 else 'graphite' if c in (3,7) else 'pipe')
   for k in [-1,1]:
    self.tube((12*d,y,h*k*.9),(x*d,y,h*k*.66),.69,'tarnish')
    P((x-.69)*d,y,k*(h-1.42)-1,2.96,ww+.22,2.22,'dust' if j%2 else 'shell',.64,.136,'alloy')
    P((x-.81)*d,y,k*(h-1.42)+.98,1.22,ww*.61,.24,'dark',.32,.056,'pipe')
   for u in [-.49,.49]:
    self.pipe([(d*(x-.7),y+u,-h+2),(d*(x+2.4),y+u,-h+4),(d*(x+3.49),y+u,0),(d*(x+2.23),y+u,h-2),(d*12,y+u,h+2)],.185,'edge')
   self.tube((d*10,y,h+1.37),(d*(x-3),y,h+1.37),.612,'slate')
 def hinge(self,d):
  P=self.panel
  for x in (22,43):
   P(d*x,-52,10.42,4.74,13.89,9.93,'slate',1.52,.243,'edge')
   P(d*x,-52,20.13,4.35,13.12,.563,'dust',1.12,.13,'pipe')
   self.rim(maps,x*d,-54,20.66,3.21)
   self.hatch(maps,x*d,-44.1,20.66,2.81,3.24,"cobalt") if x==22 else self.rack(maps,x*d,-44.1,20.66,2.81,3.24)
  for x in [28,30,33,37]:
   P(d*x,-52,18.26,.72,9.88,2.47,'pipe',.48,.079,'alloy')
   for y in (-58,-51,-44):P(d*x,y,20.64,.95,.55,.275,'dark',.22,.063,'edge')
  for y in [-63,-40]:
   for d0,x0,z0 in [(0,22,20.82),(0,44,20.84),(2,49,17.68)]:
    P(d*x0,y+d0,z0-4.31,1.33,1.13,4.86,'slate',.443,.125,'pipe')
    self.tube((d*x0,y+d0,z0+.51),(d*x0,y+d0,z0+.73),.62,'tarnish',12)
   self.pipe([(d*16,y,14),(d*22,y,20.82),(d*29,y,21.2),(d*44,y,20.84),(d*54,y+4,14.17)],.38,'tarnish')
  F=frame((51*d,-65.64,12.1),X,Z,-Y)
  self.smooth.update(len(self.f)+k for j in [0,1,2,4,5] for k in range(j*96,(j+1)*96))
  self.lathe(F,[(-12,6,'dark'),(1.5,6.42,'slate'),(2,5.94,'edge'),(2.2,5.42,'dark'),(2.14,4.61,'tarnish'),(1.83,3.98,'gap'),(2.81,3.47,'pipe')],96,'slate')
  for u in [-1,1]:
   self.pipe([(51*d,-60,11+u*3),(60*d,-54,9+u*3),(67*d,-44,8+u*3),(76*d,-29,u*3),(80*d,-14,-2+u*3)],.97,'graphite')
   for j in range(3):
    P(d*(63+j*5),-48+j*8,5+u*3-j*2,2.81,3.37,3.71,'slate',.86,.157,'edge')
 def nightshift(self):
  P=self.panel
  for d in [-1,1]:
   F=frame((d*28.72,10,2.5),Y,Z,d*X)
   P(0,4.29,-3.81,8.51,.53,5.63,'graphite',.34,.116,'pipe',F)
   self.slot(F,-2.56,4.31,1.79,3.72,.196,'warm')
   for j in range(11):
    y=-.49+j*.96
    P(y-4.1,3.71,.45,.083,.35,1.53,'pipe',.061,.033,'edge',F)
   for j in range(3):
    self.pipe([(d*(23+j*.62),18.5,4.9),(d*(24+j*.62),21.5,5.82),(d*(21+j*.62),32,5.04),(d*(17+j*.62),43,2.01)],.212,'pipe' if j else 'bronze')


 def transition(self,d):
  B=self.spine;P=self.panel
  # Nested cheek shells and wing fairings follow independent curved stations.
  for j in range(4):
   a=[(15,17,6,6),(26,17,6.83,7.3),(39,15.8,6.51,7.91),(53,13.7,5.67,7.09),(62,12.3,4.89,5.8)]
   u,v=V(a[j]),V(a[j+1])
   rows=[]
   for f,r in [(0,.928),(.058,.973),(.21,1),(.82,1),(.94,.982),(.997,.928)]:
    y,x,w,h=u.lerp(v,f);rows.append((y,x*d,-2-3*(j+f)/4,w*r,h*r))
   B(rows,['cobalt','slate','cobalt','slate'][j],'cobalt',.506)
   # Two fitted retaining bands with distinct rail caps.
   for k in (0,1):
    s0=.14+.634*k
    y,x,w,h=u.lerp(v,s0)
    side=frame((d*(x+w-.42),y,-2.-3*(j+s0)/4),Y,Z,d*X)
    P(0,0,-1.93,.367,h*.655,2.48,'cobalt',.251,.087,'pipe',side)
    P(0,0,.357,.264,h*.546,.261,'patina' if k==0 else 'slate',.151,.074,'edge',side)
    for l in (-1,1):
     P(0,l*h*.47,.592,.248,.381,.116,'pipe',.143,.045,'edge',side)
   F=frame((d*(u[1]+u[2]-.81),u[0]+3,-3-j*.66),Y,Z,d*X)
   P(0,0,-1.56,2.35,2.76,2.61,'dark',.77,.151,'pipe',F)
   if j==2:self.rack(F,0,0,1.04,1.96,2.38)
   elif j==0:self.rim(F,0,0,1.04,1.88)
   else:self.hatch(F,0,0,1.04,1.96,2.38,'dust' if j==1 else 'cobalt')
   for sign in (-1,1):
    P(sign*2.29,0,-2.67,.512,2.23,3.53,'slate',.34,.186,'pipe',F)
    for f in [-1,1]:
     self.tube(F(sign*2.29,f*1.51,.791),F(sign*2.29,f*1.51,1.18),.257,'alloy',12)
   for k in range(3):
    P(.86,-1.06+k*.29,1.189,.53,.052,.072,'stencil' if k else 'ochre',.041,.007,None,F)
  F=frame((d*76,-2,-3),X*d,V((.17,1,-.31)),V((0,.31,1)))
  for lo,hi,w,h,m in [(-6.4,4.85,10.67,7.09,'slate'),(4.61,5.44,10.31,6.94,'pipe'),(5.31,6.43,9.87,6.28,'dark'),(6.24,6.96,9.57,6.,'slate')]:
   P(0,0,lo,w,h,hi-lo,m,3.93,.235,'pipe',F)
  for k in range(13):
   x=(k-6)*1.22
   P(x,0,5.17,.232,6.56,1.37,'cobalt' if k%4 else 'patina',.147,.063,'edge',F)
  P(0,.19,6.73,9.46,5.75,1.19,'slate',1.14,.273,'edge',F)
  for x in [-6.57,6.57]:
   P(x,.33,7.85,1.48,4.64,.69,'dark',.61,.139,'alloy',F)
   self.grille(F,x,.06,8.49,1.27,4.18,10)
  P(0,.28,7.79,4.83,4.41,.37,'dark',1.27,.086,'alloy',F)
  for k in [-1,1]:
   self.hatch(F,1.91*k,.05,8.11,1.78,3.61,'slate' if k<0 else 'cobalt')
   for side in [-1,1]:
    P(4.14*k,side*2.6,8.05,.45,.961,.39,'pipe',.216,.087,'edge',F)
    self.tube(F(4.14*k,side*2.6,8.38),F(4.14*k,side*2.6,8.54),.232,'cinder',10)
  self.rim(F,1.91,.81,8.263,1.21)
  # Cable trough follows the outer arch. Brackets fade into the existing arch below the wing skin.
  for a in [-1,1]:
   self.pipe([(d*52,-49+a*3,15),(d*60,-42+a*3,15.1),(d*66,-33+a*3,11.66),(d*72,-20+a*3,6.7),(d*76,-12+a*3,2.11)],.36,'cobalt')
 def score(self,F,w,h,mat,tag,k):
  P=self.panel;U=self.U;r=self.r;C=self.C
  if r.random()>.83:return
  # Scribed angular relief around unequal inspection leaves.
  ink='cinder' if mat in ['alloy','pipe','bronze','cobalt','slate'] else 'dark' if mat not in ['dark','graphite'] else 'gap'
  side=C([-1,1]);y=U(-.36,.41)*h
  x=w*U(.26,.73)*side
  off=U(.23,.67)*side
  path=[(x,-h+.041),(x,y),(x-off,y+abs(off)),(x-off,h-.04)]
  def line(p,q,wide,m):
   a,c=p;g,j=q;t=V((c-j,g-a,0)).normalized()*wide

   self.loft([[F(u+t.x*d,v+t.y*d,z) for u,v,d in [(a,c,-1),(g,j,-1),(g,j,1),(a,c,1)]] for z in (.324,.458)],m)
  for a,b in zip(path,path[1:]):line(a,b,U(.016,.042),ink)
  if r.random()<.79:
   line((x-off,y+abs(off)),(-side*w*.99,y+abs(off)),U(.019,.046),ink)
   if w>2.18 and h>2.18:
    j=-side*(w-.617)
    n=r.randint(3,7)
    for l in range(n):
     P(j,y+abs(off)-.37-l*.129,.325,.217 if l==0 else U(.082,.194),.043,.157,'oxide' if not l else 'stencil',.022,.009,None,F)
  if w>2.59 and h>2.1 and r.random()<.66:
   a=U(.32,.64)*h
   j=-side*U(.11,.46)*w
   P(j,-a,.319,.81,.44,.156,ink,.159,.017,None,F)
   P(j,-a,.451,.75,.386,.079,C([mat,'slate','tarnish']),.126,.023,None,F)
   for b in (-.53,.53):
    P(j+b,-a,.49,.074,.225,.084,'pipe',.04,.012,None,F)
   for l in range(9):
    P(j+U(-.76,.76),-a+U(-.51,-.344),.359,U(.019,.051),U(.027,.279),.109,C(['edge','patina','alloy']),.017,.004,None,F)

 def refit(self):
  t=self.t;i=self.i;P=self.panel;B=self.spine
  self.batch('工务甲板 · '+('外伸栈台' if t else '半开工井'))
  if i==0:
   if t:
    B([(-82,0,13,5.2,2),(-68,0,16,7.1,6),(-54,0,18,6.51,6.1),(-39,0,18,5.25,3)],'slate','cobalt')
    self.saddle(0,-61,24.05,4.56)
    self.windows(frame((0,-68,21),X,Z,-Y),0,0,.96,4.2,6)
   F=frame((-35 if not t else 35,-39,12.6+.86*t),X,Y,Z)
  if i==1:
   if t:
    for d in [-1,1]:
     B([(-84,43*d,10,9,1.6),(-79,43*d,13,8,4),(-74,43*d,14,7,4.12),(-69,43*d,14,6,1.34)],'slate','pipe')
     self.grille(maps,d*43,-76.5,18.04,5.81,1.88,6)
   F=frame((42 if not t else -42,-42,13.73),X,Y,Z)
  if i==2:
   if t:
    for d in [-1,1]:
     B([(-70,d*12,10,3.28,1),(-63,d*12,12,4.16,6.6),(-45,d*12,14,3.52,9),(-31,d*12,14,2.29,4.64)],'cobalt','slate')
     self.pipe([(d*12,-59,14),(d*12,-53,21),(d*12,-46,23),(d*12,-38,18)],.471,'pipe')
   F=frame((0,-35,22.03),X,Y,Z)
  P(0,0,-2.74,5.72,4.68,3.22,'cobalt',.849,.183,'pipe',F)
  P(0,0,.36,5.02,4.18,.244,'gap',.582,.114,'tarnish',F)
  for side in (-1,1):
   P(0,side*4.08,.216,4.91,.246,1.47,'slate',.118,.076,'pipe',F)
   P(5*side,0,.191,.483,4.21,1.59,'graphite',.167,.068,'edge',F)
   for k in range(8):
    u=5.22*side;v=-3.5+k
    P(u,v,1.706,.176,.37,.139,'stencil' if k%2 else 'ochre',.064,.017,None,F)
   for j in (-3,0,3):
    self.tube(F(4.96*side,j,1.61),F(4.96*side,j,2.73),.057,'pipe',8)
   self.tube(F(4.96*side,-3,2.73),F(4.96*side,3,2.73),.063,'tarnish')
  P(0,-2.66,.51,4.51,1.29,.361,'pipe',.391,.123,'edge',F)
  for x in range(-4,5):
   self.tube(F(x,-1.93,.84),F(x,3.6,.84),.211,self.C(['pipe','cobalt','patina']))
  # Canvas travel covers and an unsorted cluster of strapped cases
  for i in range(4):
   x=-3.54+1.63*i;y=-2.18+.31*(i%2)
   P(x,y,.841,.691,.693,.961,'oxide' if i==1 else 'ochre' if i==2 else 'dust',.092,.063,'edge',F)
   for u in [-.425,.425]:P(x+u,y,.836,.069,.724,1.017,'graphite',.041,.021,None,F)
  self.pipe([F(-4,2,.8),F(-3,2,1.52),F(-3,1,1.61),F(-1,-.62,1.36),F(.36,-.17,1.37),F(.35,.51,1.4),F(-.4,.82,1.5),F(-.96,.26,1.63),F(3.99,-2,.79)],.103,'ochre')
  for side in (-1,1):
   for j in range(44):
    P(self.U(-4.37,4.37),side*self.U(3.861,4.221),1.608,self.U(.036,.214),self.U(.04,.116),.099,self.C(['edge','patina','alloy','cinder']),.019,.005,None,F)
  a=radians(36 if t else 70)
  def lid(x,y,z):return F(x,3.71-y*cos(a)+z*sin(a),1.31+y*sin(a)+z*cos(a))
  for x in [-2.29,2.29]:
   self.tube(F(x-1.81,3.71,1.31),F(x+1.81,3.71,1.31),.397,'pipe')
   P(x,1.814,-.17,2.19,1.887,.35,'slate' if not t else 'shell',.287,.078,'alloy',lid)
   P(x,1.77,-.274,1.92,1.53,.191,'cobalt',.262,.041,'pipe',lid)
   self.slot(lid,x,3.18,.16,1.6,.156,'warm')
   self.tube(F(x,1.32,.65),lid(x,2.31,-.21),.099,'pipe')
   self.tube(F(x,1.32,.65),lid(x,1.57,-.26),.174,'patina')

 def saddle(self,x,y,z,r):
  self.lathe(frame((x,y,z),X,Y,Z),[(-4.15,r*1.169,'dark'),(-.72,r*1.169,'cobalt'),(-.32,r*1.086,'pipe'),(.014,r*1.052,'slate')],36,'slate')
  self.rim(maps,x,y,z,r*.95)

 def cowl(self,d):
  F=frame((12*d,64,-5),X,Z,Y)
  P=self.panel
  P(0,0,-2.18,4.28,5.14,2.66,'slate',2.51,.26,'alloy',F)
  P(0,0,.283,3.66,4.51,.409,'pipe',2.26,.092,'edge',F)
  P(0,0,.646,3.25,4.17,.281,'cobalt',2.11,.115,'pipe',F)
  self.grille(F,0,.28,.884,2.41,2.93,9)
  self.slot(F,0,-2.94,.903,1.47,.19,'warm')
  for u in (-1,1):
   P(2.89*u,0,.773,.361,2.23,.45,'alloy',.221,.094,'pipe',F)
  y=66+5*self.t
  F=frame((84*d,y,-24),X,Z,Y)
  # Flush tapered blade shoes replace the circular caps.
  def shoe(seq,m,n):
   self.spine([(y+t,84*d,z,w,h) for t,z,w,h in seq],m,n,.48)
  shoe([(-12.1,-23.1,4.19,3.62),(-9.12,-23.6,4.46,4.12),(-6,-24,4.23,4.34),(-2,-24,3.86,3.86),(2,-24.3,3.11,3.26),(3,-24.4,2.55,2.68)],'slate','cobalt')
  shoe([(-6.81,-23.96,4.15,4.32),(-6.64,-23.96,4.35,4.49),(-5.69,-24,4.34,4.46),(-5.47,-24,4.14,4.24)],'pipe','patina')
  P(0,-.4,2.84,2.41,2.39,.338,'graphite',1.1,.097,'pipe',F)
  P(0,-.4,3.09,2.01,1.88,.281,'dark',.83,.091,'slate',F)
  for u in (-1,1):
   self.slot(F,u*.81,-.41,3.33,.657,.33,'low')
   def J(x,t,z):return (84*d+x,y+t,-20.346-.138*t+z)
   P(1.47*u,-1.99,-.683,1.14,3.231,.891,'graphite',.284,.089,'pipe',J)
   for a in range(3):
    P(1.47*u,-3.63+a*.894,.132,.884,.207,.243,'cobalt' if a else 'patina',.128,.042,'edge',J)
 def underside(self):
  i=self.i;P=self.panel
  self.batch('下层 · 舱门导轨与加固框')
  y,z,w,h=[(-41,-16.52,10.75,5.9),(52,-16.38,12.6,5.6),(-21,-11.49,9.47,4.71)][i]
  F=frame((0,y,z),X,Y,-Z)
  for d in (-1,1):
   for j in range(3):
    yj=(h+1.44-.41*j)*d
    P(0,yj,-3,w+1.46-j*.61,.66,3.57+j*.64,'slate' if j!=1 else 'pipe',.44,.132,'alloy',F)
   for a in [-.82,-.48,-.21,.36,.69]:
    P(w*a,d*(h-.34),2.58,.556,.57,.46,'cobalt',.214,.073,'pipe',F)
    for k in range(7):
     P(w*a+self.U(-.72,.72),d*(h-.34)+self.U(-.33,.33),2.657,.059,self.U(.04,.21),.081,self.C(['pipe','patina','edge']),.023,.008,None,F)
   for k in range(2):
    x=d*(w+.55+k*.84)
    P(x,0,-3,.52,h+1.31,5.33-k*.69,'slate',.46,.188,'pipe',F)
    self.tube(F(x,-h*.95,2.31-k*.69),F(x,h*.95,2.31-k*.69),.231,'pipe')
   self.slot(F,.39*w*d,h-.51,2.703,2.24,.143,'warm')
   if i==1:
    x=17*d
    for j in range(2):
     def bed(a,b,z):return (x+d*(a+j*4.6),32+b,-17+.52*j-z)
     P(0,0,-2.67,2.34,10.44,3.25,'slate',.714,.141,'edge',bed)
     P(0,0,.438,2.13,9.89,.267,'gap',.591,.111,'pipe',bed)
     for side in [-1,1]:
      P(1.96*side,0,.637,.207,9.77,.676,'pipe',.129,.064,'edge',bed)
     for a in range(12):
      def vent(u,v,t):return bed(u,(a-5.5)*1.52+v,t+v*.83)
      P(0,0,.564,1.82,.544,.51,'cobalt' if a%4 else 'patina',.159,.079,'pipe',vent)
   elif i==0:
    for u in (21,23):
     self.pipe([(d*u,-81,-8),(d*u,-73,-12.3),(d*u,-52,-14.13),(d*(u-2),-26,-14.6),(d*(u-3),-7,-10)],.45,'cobalt')
    for y0,z0 in [(-66,-12.92),(-53,-14.09),(-34,-14.47)]:
     x0=22 if y0<-52 else 20.66
     P(d*x0,y0,z0-.32,1.93,.379,3.16,'cobalt',.256,.099,'pipe')
     for dx in [-1,1]:
      x=(x0+dx)*d
      self.tube((x,y0-.491,z0),(x,y0+.491,z0),.657,'alloy',20)
      self.tube((x,y0-.27,z0),(x,y0+.27,z0),.714,'patina',20)
      P(x,y0,z0-.86,.269,.327,.294,'pipe',.114,.046)
    for u in [21,23]:
     self.tube((d*u,-76,-10),(d*u,-71,-12.8),.774,'pipe',24)
     self.tube((d*(u-2.794),-10,-10.72),(d*(u-2.61),-13,-11.46),.749,'slate',24)

 def prism(self,d):
  # Closed decorative light wells in a cloverleaf armour mask.
  P=self.panel;F=frame((43*d,-88,-1),X,Z,-Y)
  P(0,0,-2.21,13.36,12.66,3.13,'slate',4.74,.296,'pipe',F)
  P(0,0,.71,12.71,11.96,.719,'gap',4.35,.163,'alloy',F)
  for k in [-1,1]:
   for j in [-1,1]:
    P(k*12.18,j*3.96,.88,.93,3.91,3.86,'graphite',.71,.141,'pipe',F)
    for h in (-1,1):
     P(k*12.16,j*3.96+h*2.81,4.53,.71,.682,.393,'cobalt',.265,.12,'edge',F)
   P(k*12.19,0,4.62,.51,2.2,.327,'oxide',.61,.061,'pipe',F)
   P(0,k*11.42,.74,8.19,1.21,3.86,'cobalt',.85,.213,'edge',F)
   for j in range(-4,5):
    P(j*1.59,k*11.48,4.54,.54,.638,.261,'patina' if j%4==1 else 'pipe',.17,.063,'slate',F)
  for a in [-1,1]:
   for k in [-1,1]:
    H=frame(F(5.57*a,5.17*k,0),X,Z,-Y)
    self.lathe(H,[(-.87,5.04,'dark'),(1.89,5.12,'cobalt'),(2.464,4.97,'alloy'),(2.58,4.81,'cinder'),(3.26,4.81,'graphite'),(3.5,4.51,'pipe'),(3.53,3.94,'cobalt'),(3.24,3.77,'bronze'),(1.71,3.68,'cinder'),(1.6,3.01,'dark'),(1.78,2.66,'pipe'),(1.82,2.49,'tarnish'),(1.86,2.33,'glass')],64,'honey')
    for m in range(8):
     ang=tau*(m+.5)/8
     def leaf(x,y,z):return H(y*cos(ang)-x*sin(ang),y*sin(ang)+x*cos(ang),z)
     P(.04,4.34,3.39,1.464,.532,.518,'cobalt' if m%3 else 'slate',.25,.104,'pipe',leaf)
     P(0,3.48,1.58,.43,.451,1.33,'patina',.237,.157,'edge',leaf)
     P(0,2.19,1.81,.397,.448,.23,'cinder' if m%2==0 else 'bronze',.107,.036,'cinder',leaf)
    length=7.82+(1.29 if a*d<0 else 0)+.71*k+.83*self.t
    self.smooth.update(len(self.f)+k for j in [0,2,3,5,9] for k in range(48*j,48*(j+1)))
    self.lathe(H,[(1.01,3.46,'pipe'),(3.87,3.37,'patina'),(4.36,3.42,'cobalt'),(4.61,3.22,'edge'),(length-1.17,2.97,'graphite'),(length-.86,3.06,'slate'),(length-.23,3.02,'pipe'),(length,2.79,'graphite'),(length,2.25,'cinder'),(length-.18,2.13,'edge'),(length-2.21,2.02,'cobalt'),(length-2.3,1.62,'pipe')],48,'gap')
    for u in (-1,1):
     P(0,u*2.931,3.08,1.53,.484,length-2.69,'slate',.35,.094,'pipe',H)
     P(0,u*2.942,length+.348,1.22,.297,.173,'oxide' if u>0 else 'cobalt',.14,.037,'pipe',H)
     for g in range(3):P(u*2.98,0,4.11+g*.839,.417,1.232,.319,'patina' if g==0 else 'cobalt',.14,.048,'edge',H)
    for m in range(16):
     a0=tau*(m+.13*length)/16
     def step(u,v,w):return H((2.073-.029*w+v)*cos(a0)-u*sin(a0),(2.073-.029*w+v)*sin(a0)+u*cos(a0),length-1.34+w)
     P(0,0,0,.374,.119,.87,['temper','patina','burnt','pipe','cinder','cobalt','alloy'][(m*3+k+int(length*10))%7],.046,.032,'pipe',step)
     if m%3==1:P(0,.331,1.247,.301,.139,.149,'tarnish' if m%2 else 'cobalt',.066,.024,'edge',step)
    self.lathe(H,[(length-2.6,1.61,'cinder'),(length-2.24,1.58,'honey'),(length-2.169,1.26,'bronze'),(length-2.055,.82,'dark')],8,'glass')
  self.rim(F,0,0,1.41,1.97)
  for a in [-1,1]:
   def apron(u,v,h):return (43*d+u,-88+v,a*(12.84+.262*v+h)-1)
   P(0,.1,-2.44,8.32,5.43,3.57,'cobalt',1.961,.25,'pipe',apron)
   for k in [-1,1]:
    P(3.694*k,0,1.027,3.6,4.81,.461,'slate',.819,.129,'edge',apron)
    self.hatch(apron,3.69*k,.1,1.461,2.81,3.741,'cobalt' if self.t else 'slate')
    P(7.862*k,0,-3.24,.593,4.18,4.72,'graphite',.421,.171,'pipe',apron)
    for m in (-1,1):P(7.862*k,2.33*m,1.35,.467,.66,.419,'pipe',.221,.131,'edge',apron)
 def engine_room(self):
  F=frame((0,104,0),X,Z,Y);P=self.panel
  P(0,0,-7.24,18.15,8.6,7.96,'slate',4.52,.42,'edge',F)
  P(0,0,.42,17.8,8.31,1.02,'dark',4.67,.211,'alloy',F)
  for d in (-1,1):
   for k in (-1,1):
    P(d*11.3,k*6.78,1.29,3.53,.772,.806,'cobalt',.59,.13,'pipe',F)
    self.slot(F,d*11.3,k*6.78,2.04,2.79,.261,'cold')
  for j in [0,-1,1]:
   a=len(self.v)
   self.nozzle(11.62*j,-106.1 if j else -107.5,0,4.66 if j else 6.29)
   for k in range(a,len(self.v)):
    x,y,z=self.v[k];self.v[k]=(x,-y,z)
  for d in [-1,1]:
   self.spine([(y,0,d*z,w,h) for y,z,w,h in [(88,8.15,16.44,1.84),(96,9.54,15.41,2.19),(101,8.48,12.92,1.38),(103.6,8.21,10.92,.519)]],'cobalt','pipe')
   def shroud(x,y,h):
    return (x,99.25+y,d*(10.46-.265*y+h))
   P(0,0,-1.44,9.51,4.08,1.76,'slate',1.22,.193,'edge',shroud)
   for t in (-1,1):
    P(t*12.31,0,-4.37,1.26,4.29,4.74,'cobalt',.697,.171,'pipe',shroud)
    for j in range(4):P(t*12.31,-2.68+1.57*j,.241,.921,.368,.213,'pipe' if j%2 else 'patina',.142,.052,'edge',shroud)
    self.grille(shroud,t*4.92,0,.28,3.9,3.48,8)
 def backbone(self):
  self.batch('舰桥 · 分层侧廊与防滑步道')
  P=self.panel
  for d in [-1,1]:
   F=frame((d*10.24,-12,20.31),Y,Z,d*X)
   P(0,0,-2.17,15.21,1.95,2.05,'dark',1.34,.174,'pipe',F)
   for side in [-1,1]:
    P(-.3,1.49*side,-.71,15.87,.376,1.23,'slate',.314,.109,'pipe',F)
   for j in range(7):
    x=-12.6+j*4.13
    if j in (0,4,5):self.windows(F,x,0,-.009,1.86,4,'warm')
    else:self.grille(F,x,0,-.04,1.874,.879,5)
    P(x-1.96,0,-.28,.156,1.42,.641,'pipe',.108,.054,'edge',F)
   for k in range(3):
    self.pipe([(d*(12.04+.51*k),-31,17),(d*(12.04+.51*k),-25,18.9),(d*(11.92+.51*k),-8,18.3),(d*(11.21+.51*k),1,17.7),(d*10,9,16)],.184,'pipe' if k else 'tarnish')
   for j,y in enumerate([-70,-65,-57,-50,-46]):
    for k in [-1,1]:
     x=d*(8.4+k*2.19)
     P(x,y,15.1,.671,1.62,4.77 if j<4 else 4.14,'cobalt',.341,.153,'pipe')
     P(x,y,19.622 if j<4 else 19.104,.49,1.16,.31,'patina' if j==2 else 'slate',.219,.08,'edge')
   for x in (7.47,8.93):
    self.tube((d*x,-23,23.06),(d*x,-8,22.37),.092,'alloy')
    for j in range(6):self.tube((d*x,-23+j*3,20.87),(d*x,-23+j*3,23.06-.139*j),.086,'pipe')
   for j in range(19):
    P(d*8.2,-22.8+.751*j,21.18,.879,.234,1.874-j*.032,'cobalt' if j%4 else 'patina',.116,.08,'pipe')
 def fairings(self,d):
  P=self.panel
  for x,z in [(22,16),(43,17.24)]:
   F=frame((x*d,-39,z),d*X,Z,Y)
   for side in [-1,1]:
    P(0,side*2.11,-4.43,4.91,.424,6.25,'cobalt',.343,.171,'pipe',F)
   P(0,0,-2.64,4.31,2.05,3.81,'dark',1.15,.177,'edge',F)
   for j in range(7):
    P((j-3)*1.07,0,.75,.195,1.87,.973,'slate',.132,.088,'pipe',F)
   for side in [-1,1]:
    self.pipe([F(3.7*side,4.21,-7),F(3.7*side,4.18,-1.9),F(3.7*side,1.32,2.06),F(3.7*side,-2.61,2.06),F(3.7*side,-3.47,-.71)],.239,'pipe')
  # Recessed utility well beneath the arch, recessed lip and unequal terminations
  F=frame((32.87*d,-35.71,12.33),d*X,Z,Y)
  P(0,-.74,-6.67,8.64,3.084,7.26,'cobalt',1.32,.192,'pipe',F)
  P(0,-.74,.31,8.16,2.624,.544,'gap',.751,.154,'slate',F)
  for side in (-1,1):
   P(0,-.74+2.674*side,.05,8.23,.294,1.16,'slate',.217,.096,'pipe',F)
  self.slot(F,1.54,-2.749,.826,2.629,.17,'warm')
  for j in range(4):
   x=28+j*3.34
   F=frame((d*x,-34.94,12.12-j*.367),d*X,Z,Y)
   P(0,0,-4,.963,1.161,4.453,'slate',.381,.137,'pipe',F)
   self.lathe(F,[(.246,.742,'dark'),(.572,.827,'pipe'),(.681,.791,'tarnish'),(.775,.678,'edge'),(.847,.556,'cobalt')],24,'dark')
   self.tube(F(0,0,.811),F(0,.811,.812),.372,'patina',20)
   for u in (-1,1):
    self.tube(F(.732*u,-.589,.24),F(.732*u,-.589,.746),.191,'alloy',10)
   self.tube(F(0,.41,.71),F(0,.91,.71),.584,'tarnish' if j%2 else 'alloy',20)
   self.pipe([(d*x,-50,18),(d*x,-38,18.62),(d*x,-36,16.81),(d*x,-34.21,13.35-j*.367),(d*x,-34.16,12.29-j*.367)],.397,'pipe' if j!=2 else 'patina')
   for y,z in [(-37.22,17)]:
    P(d*x,y,z,1.12,1.74,.579,'cobalt',.34,.124,'pipe')

 def scuff(self,F,w,h,mat,tag,k,j,ix,jt):
  # Local wear around sprung panel locks. The surrounding finish stays intact.
  r=random.Random(337*int(self.serial)+k*127+j*67+ix*11+jt*13)
  x=w*.64*r.choice((-1,1));y=h*r.uniform(-.59,.59)
  for side in (-1,1):
   u=x+side*.51
   self.panel(u,y,.314,.36,.65,.159,'cinder',.126,.037,'patina',F)
   self.panel(u,y,.433,.276,.513,.117,'pipe',.106,.034,'edge',F)
   self.panel(u,y,.529,.096,.322,.066,'graphite',.051,.017,None,F)
  for l in range(35):
   a=r.uniform(0,tau);rad=r.uniform(.65,1.27)
   u=x+rad*cos(a);v=y+rad*sin(a)*.916
   if abs(u)>w-.15 or abs(v)>h-.28:continue
   m=r.choice(['temper','cobalt','edge','pipe','patina'] if mat!='oxide' else ['pipe','slate','alloy','dust'])
   size=r.uniform(.026,.103)
   self.loft([[F(u+p*size,v+q*size,z) for p,q in [(-.84,-.72),(.67,-1.7),(1,.69),(-.23,1.28)]] for z in (.366,.459)],m)
