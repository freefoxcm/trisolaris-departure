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
   self.nozzle(23*d,-85,-5,2.51)
   self.batch(('左' if d==-1 else '右')+' · 分段肩甲与内凹船坞')
   B([(y,d*x,z,w,h) for y,x,z,w,h in [(-19,33,0,9,8),(-7,32,0,9,7.6),(-4,31,0,7,5.61),(-2,30,0,6,4.17)]],'dark')
   F=frame((d*31,-2.18,.18),X,Z,Y)
   P(0,0,-.51,5.82,3.99,.81,'graphite',1.72,.18,'pipe',F)
   for side in [-1,1]:
    for k in range(3):
     x=d*(4.44-.54*k)
     self.tube(F(x,0,.28),F(x-d*1.53,2.46*side,.28),.115,'amber',8)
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
   self.dock(frame((d*26,10,2.18),Y,Z,d*X),7.68,3.28)
   self.windows(frame((d*23,29,1.44),Y,Z,d*X),0,0,0,6.47,9)
   for k in range(2):
    def rim(x,y,z):return (d*(7.6-.041*(y-62)+x),y,6.11-.081*(y-62)+z)
    for a,c in [(45,62.3),(63,79),(79.6,93.4),(94.08,104)]:
     P((k-.5)*3.2,(a+c)/2,-1.21,.8,(c-a)*.5,1.58,'dark',.48,.116,'edge',rim)
     P((k-.5)*3.2,(a+c)/2,.311,.295,(c-a)*.5-.63,.16,'amber' if k else 'tarnish',.165,.048,None,rim)
   for y in [-58,-51,-44,-23,-17]:
    B([(y-1.48,32*d,11,3.33,1.78),(y,32*d,13.31,3.14,1.65),(y+2,32*d,12,2.93,1.83)],'graphite')
  self.batch('琥珀舷窗与上层甲板')
  B([(-36,0,18,10,2.61),(-24,0,20,10,3.13),(-5,0,19,10.3,3.08),(6,0,18,8.6,2.89)],'graphite','alloy')
  # Raked, translucent canopy with steel mullions
  B([(2,0,16,8.57,2.71),(12,0,17,8.4,4.04),(23,0,15,7.86,4.33),(37,0,11,6.53,2.74),(39,0,9,5.73,1.87)],'glass','bronze')
  def wind(u,y,h):return (u,y,20.06-.407*(y-23)+h)
  P(0,29.64,-.65,6.19,6.57,.68,'bronze',.86,.106,'edge',wind)
  for j in range(5):
   P((j-2)*2.29,29.65,-.06,1.025,5.86,.191,'honey' if j!=1 else 'glass',.41,.046,'bronze',wind)
  for d in [-1,1]:
   self.pipe([(d*5.88,22.98,20.34),(d*5.67,35.63,15.04),(d*4.67,37.73,13.81)],.203,'edge')
   self.windows(frame((d*8.57,16.2,17.4),Y,Z,d*X),0,0,.05,5.49,9,'amber')
   self.slot(wind,d*5.83,29.68,.15,.16,4.27,'amber')
  P(0,-17.4,21.48,6.12,10.49,1.64,'dark',1.66,.277,'edge')
  self.rim(maps,0,-19,23.1,4.54)
  self.stamp(maps,0,-10.7,23.113,4.51,self.serial)
  self.grille(maps,0,56,6.011,3.61,5.18,10)
  for d in [-1,1]:
   B([(-80,9*d,12,3.4,2),(-71,8*d,16,3.51,3.6),(-50,8*d,17,3,3.18),(-40,8*d,17,2.48,2.12)],'dark','pipe')
   P(9*d,-61,19.1,2,8.61,1.37,'alloy',1,.166,'edge')
   self.grille(maps,9*d,-61,20.43,1.55,6.49,13)
  self.batch('下层坞口')
  self.dock(frame((0,-41,-17.1),X,Y,-Z),10.75,5.9)
  for j in range(3):self.rim(frame((0,-27,-16.88),X,Y,-Z),(j-1)*8,0,.1,3.69)
 def beta(self):
  P=self.panel;B=self.spine
  for d in (-1,1):
   self.batch(('左' if d<0 else '右')+' · 四联离子尾舱')
   F=frame((43*d,-88,-1),X,Z,-Y)
   P(0,0,-1,13.14,12.21,1.51,'dark',4.86,.205,'edge',F)
   for j in [-1,1]:
    for k in [-1,1]:
     self.nozzle(43*d+6.05*j,-89,-1+5.8*k,5.41)
   self.windows(F,0,10.82,.51,5.48,8,'ice')
   for u in [-1,1]:
    for j in range(3):
     x=43*d+u*(11.17+j*.61)
     self.pipe([(x,-87,4),(x,-86,9),(x,-80,12),(x,-68,13),(x,-40,12),(x-3*d,-28,8)],.283,'pipe' if j else 'tarnish')
   P(42*d,-64,14.61,8.62,12,1.11,'shell',1.49,.19,'edge')
   P(42*d,-66,15.65,7.9,7.12,.374,'slate',.77,.111,'edge')
   self.stamp(maps,42*d,-66,16.016,8.8,self.serial)
   self.grille(maps,42*d,-54.99,15.697,5.46,1.78,4)
   self.dock(frame((d*42,-23,-.66),X,Z,Y),7.36,4.17)
   self.batch(('左' if d<0 else '右')+' · 开放式肋架')
   # Respect the space visible between the spine and both outriggers.
   for j in range(7+self.t):
    y=-72.4+j*5.4;x=(12.23+(y+68)*.035)*d
    z=8.51+.98*cos(j*.76)
    self.spine([(q,19*d,z-.41,10,1.22) for q in [y-1.08,y-.79,y+.79,y+.94]],'pipe','edge')
    for sign in [-1,1]:
     self.tube((x,y,6.6*sign),(29*d,y+1.8,11.33*sign),.52,'bone',8)
     self.tube((10*d,y,-6.1*sign),(29*d,y+1.8,10.73*sign),.411,'pipe' if j%3 else 'oxide')
     P(27*d,y+1,10*sign,2.42,1.06,1.65,'slate',.38,.099,'edge')
   # Rising flutes are exposed in the midship notch.
   for j in range(8):
    y=-20+j*4.59
    x=(17.74+j*2.31)*d
    B([(y+q,x*.903,-1,abs(x)*.204,hh) for q,hh in [(-1.52,5+j*.9),(-.71,8+j*1.12),(.96,8+j*1.12),(1.61,6+j*1.12)]],'pipe','shell',.74)
    self.tube((10*d,y,12.81+j*.36),(x,y+1,6.22+j*.91),.55,'edge')
   self.windows(frame((36*d,48,0),Y,Z,d*X),0,0,.86,9,14)
   for x in [18.4,24.2]:
    P(d*x,43,15.6,2.18,14.7,2.84,'graphite',.81,.142,'edge')
    self.grille(maps,d*x,43,18.38,1.78,13.61,24)
  self.batch('下层船坞及尾锥')
  B([(-83,0,0,6,4),(-71,0,2,11,8),(-59,0,4,10,8),(-43,0,3,8,7)],'shell','edge',.72)
  for d in [-1,1]:
   self.nozzle(d*3.3,-83,0,2.46)
   P(5*d,-44,12.19,2,8,1.46,'oxide',.52,.119,'edge')
   self.rim(maps,d*4.67,37,22.23,3.5)
  self.grille(maps,0,-18,18.74,6,9.51,15)
  self.dock(frame((0,52,-16.84),X,Y,-Z),12.6,5.6)
 def gamma(self):
  P=self.panel;B=self.spine;t=self.t
  self.nozzle(0,-79,2,8.01)
  self.batch('前端舱口 · 分段护颚')
  F=frame((0,94.94,-6.5),X,Z,Y)
  P(0,0,-.41,4.22,3.2,.88,'dark',1.53,.16,'edge',F)
  self.slot(F,0,0,.5,3.58,.76,'hot')
  for d in [-1,1]:
   B([(y,d*x,z,w,h) for y,x,z,w,h in [(10,16,-4,4,4),(27,17,-2,6,6),(40,15,-2,5.7,7),(57,13,-4,5.4,6),(64,12,-5,4,5)]],'slate','pipe',.66)
   self.rack(frame((d*20,35,-1),Y,Z,X*d),0,0,.48,2.9,3.41)
   self.nozzle(d*14,-59,-4,4.56)
   self.rim(frame((d*19.77,-27,1),Y,Z,d*X),0,0,0,6.3)
   self.dock(frame((d*18,-11,1.4),Y,Z,d*X),6.9,3.13)
   self.batch(('左' if d<0 else '右')+' · 折翼骨架')
   for j in range(4):
    x=d*(24+j*6.96)
    P(x,-53.4,17,3,11.63,2.72,'dark',.84,.18,'edge')
    self.grille(maps,x,-53.4,19.65,2.47,9.63,14)
   for q in [-1,1]:
    self.pipe([(d*11,-54+q*12,11),(d*20,-54+q*12,17.35),(d*35,-54+q*12,19.86),(d*53,-47+q*11,19.7),(d*64,-35+q*9,14),(d*75,-13+q*7,4.56)],.587,'pipe')
   B([(-56,53*d,12,5,4),(-47,53*d,15,6,8),(-39,53*d,16,5.72,8),(-35,53*d,12,3.72,6)],'slate','edge',.68)
   P(53*d,-44,23.1,3,4.84,1.03,'shell',.78,.089,'edge')
   self.stamp(maps,53*d,-44,24.115,3.88,self.serial,'dark')
   self.batch(('左' if d<0 else '右')+' · 低垂翼梢')
   B([(-22,70*d,-4,7,3),(-3,77*d,-6,10,7),(18,80*d,-13,7,7),(42,82*d,-20,5,5),(61+5*t,84*d,-24,3.41,4.11),(66+5*t,84*d,-24,1.74,2.89)],'slate','alloy',.68)
   for sign in [-1,1]:
    B([(y,d*(x+sign*1.98),z,.56,.82) for y,x,z in [(14,80,-6.44),(32,81,-12.33),(53,83,-18.11),(61+5*t,84,-20.47)]],'blue','ice')
   self.slot(frame((d*84,65.96+5*t,-24),X,Z,Y),0,0,.04,1.43,1.08,'ice')
   self.nozzle(66*d,-35,3,6.54)
  self.batch('中轴 · 机库与腹甲')
  self.dock(frame((0,-21,-11.92),X,Y,-Z),9.47,4.71)
  P(0,-26,20.04,6.87,13.44,1.865,'dust',2.1,.26,'edge')
  self.grille(maps,0,-24,21.872,5,8.74,12)
  self.rim(maps,0,-50,21.87,4.53)
  self.windows(frame((0,15,11),X,Z,Y),0,0,1.14,6.43,9,'ice')
