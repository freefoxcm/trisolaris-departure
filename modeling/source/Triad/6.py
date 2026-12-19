from pathlib import Path
D=Path(__file__).parent
def get(name):
 p=D/(name+'.py')
 q=D/'r5'/p.name
 if not q.exists():q.write_bytes(p.read_bytes())
 return q.read_text(encoding='utf8')
def put(name,s):
 compile(s,name,'exec')
 (D/(name+'.py')).write_text(s,encoding='utf8')
s=get('yard').replace('  self.nozzle(0,-79,2,8.01)','  self.nozzle(0,-80,2,8.01)').replace('   self.nozzle(66*d,-35,3,6.54)',"""   B([(-56,66*d,3,6.4,6.42),(-50,66*d,3,8.5,8.31),(-43,66*d,4,9.8,8.75),(-28,67*d,2,8,7)],'cobalt','slate',.76)
   self.nozzle(66*d,-56,3,5.69)""")
s=s.replace('51*d,-60,12.1','51*d,-65.64,12.1').replace("(-7,6,'dark')","(-12,6,'dark')").replace("  for y in [-63,-40]:","""  for y in [-63,-40]:
   for d0,x0,z0 in [(0,22,20.82),(0,44,20.84),(2,49,17.68)]:
    P(d*x0,y+d0,z0-4.31,1.33,1.13,4.86,'slate',.443,.125,'pipe')
    self.tube((d*x0,y+d0,z0+.51),(d*x0,y+d0,z0+.73),.62,'tarnish',12)""")
s=s.replace("   self.nozzle(23*d,-85,-5,2.51)","""   F=frame((d*10,-97,0),X,Z,-Y)
   P(0,0,-1.6,8.14,8.93,1.88,'cobalt',3.9,.25,'pipe',F)
   self.windows(F,0,7.43,.24,3.77,7,'amber')
   self.grille(F,0,-8.31,.26,3.87,.69,3)
   for u in [-1,1]:
    self.tube(F(7.25*u,-4.22,.21),F(7.25*u,4.1,.21),.44,'pipe')
   self.nozzle(23*d,-85,-5,2.51)""")
s=s.replace('  self.rim(maps,0,-50,21.87,4.53)',"""  self.saddle(0,-50,21.87,4.53)""").replace('self.rim(maps,0,-61,24.05,4.56)','self.saddle(0,-61,24.05,4.56)').replace('self.rim(maps,d*4.67,37,22.23,3.5)','self.saddle(d*4.67,37,22.23,3.5)').replace('  self.rim(maps,0,-19','  self.saddle(0,-19')
s=s.replace('  self.batch(\'下层船坞及尾锥\')',"""  self.batch('前部外廊与分层舷窗')
  F=frame((0,104,0),X,Z,Y)
  P(0,0,-1.81,15.8,5.7,2.99,'cobalt',2.14,.217,'edge',F)
  P(0,0,1.05,14.64,5.12,.381,'gap',1.96,.136,'alloy',F)
  self.windows(F,0,2.73,1.45,9.21,14,'warm')
  P(0,3.84,1.2,10.6,.43,2.03,'slate',.36,.145,'pipe',F)
  for j in range(-3,4):
   x=j*3.18
   if j==0:self.rim(F,0,-1,1.39,2.19)
   else:
    self.hatch(F,x,-1.59,1.38,1.46,2.59,'slate' if j%2 else 'alloy')
    self.grille(F,x,-1.59,1.539,1.17,1.85,8)
  for d in [-1,1]:
   P(d*12.76,0,.68,1.31,3.38,2.42,'dust',.84,.192,'pipe',F)
   self.slot(F,d*12.77,.21,3.08,.53,2.08,'ice')
   for h in [4.37,5.03]:
    self.pipe([(d*13,103,h),(d*14.7,98,h+4),(d*15.3,85,h+9),(d*15.3,68,h+12)],.22,'pipe')
   self.windows(frame((d*32.1,74,0),Y,Z,d*X),0,0,.91,7.94,12,'ice')
  self.batch('下层船坞及尾锥')""")
s+="""
 def saddle(self,x,y,z,r):
  self.lathe(frame((x,y,z),X,Y,Z),[(-4.15,r*1.169,'dark'),(-.72,r*1.169,'cobalt'),(-.32,r*1.086,'pipe'),(.014,r*1.052,'slate')],36,'slate')
  self.rim(maps,x,y,z,r*.95)
"""
put('yard',s)
s=get('plates').replace('min(.52,wa*.229,ha*.16)','min(.139 if tag in ("Mantle","Bridge","Pod") else .288,wa*.13,ha*.105)').replace("'Pod' and not it","'Pod' and not it or tag=='Mantle' and it")
put('plates',s)
s=get('forge').replace("(-.71,.88,'gap')","(-.87,.88,'gap')").replace("(.61,.76,'dark'),(.51,.72,'cinder'),(.24,.69,'cobalt'),(.19,.65,'dark'),(.176,.59,lamp),(.1,.536,'blue'),(.094,.502,'dark'),(.018,.41,'pipe'),(-.018,.37,'blue')","(.61,.76,'patina'),(.567,.74,'cinder'),(.43,.724,'tarnish'),(.31,.696,'cobalt'),(.16,.63,'cinder'),(.11,.602,'pipe'),(.045,.574,lamp),(.03,.536,'cold'),(.022,.502,'dark'),(-.012,.41,'cobalt'),(-.023,.37,'low')").replace(".034,.285,'ice'",".034,.285,lamp").replace(".099,.268,'tarnish'",".099,.268,'cobalt'").replace(".101,.176,'blue'",".101,.176,'low'")
s=s.replace("  for k in range(12):\n   th=","""  for k in range(19):
   a=tau*k/19
   def leaf(u,v,w):return L((.689+w+(v-.344)*.197)*cos(a)-u*sin(a),(.689+w+(v-.344)*.197)*sin(a)+u*cos(a),v)
   self.panel(0,.35,-.024,.108,.212,.037,self.C(['cobalt','patina','cinder','pipe','cinder']),.008,.002,'edge',leaf)
   if k%3==0:self.panel(0,.214,-.031,.093,.031,.019,'cold' if k%2 else 'low',.006,.002,None,leaf)
  for k in range(12):
   th=""")
put('forge',s)
