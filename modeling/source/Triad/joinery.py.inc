 def fasten(self,F,w,h,mat,tag,k):
  if min(w,h)<.76:return
  r=self.r;U=self.U;P=self.panel
  def chip(x,y,z,a,c,m):
   self.loft([[F(x+u*a,y+v*c,l) for u,v in [(-1,-.7),(.81,-1),(1,.63),(-.7,1)]] for l in (z-.018,z+.012)],m)
  if r.random()<.59:
   x=(w-.38)*self.C([-1,1]);y=-h+.51
   for j in range(min(6,1+int(h/1.22))):
    yj=y+(2*h-1.02)*(j/max(1,min(5,int(h/1.22))))
    chip(x,yj,.44,.092,.098,'gap')
    chip(x,yj,.456,.042,.047,'pipe')
  if min(w,h)>1.45 and r.random()<.42:
   x=self.C([-1,1])*(w-.69);y=U(-.47,.47)*h
   chip(x,y,.44,.173,.59,'dark' if mat!='dark' else 'dust')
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
    y=-68+j*12.36
    z=side*(8.54+j*.44)
    for k in [0,1]:
     u=y+2.26*k
     self.pipe([(d*7,u,z*.58),(d*13,u,z),(d*20,u+1.5,z),(d*27,u+3,z*1.19),(d*36,u+3,z*.88)],.82 if k==0 else .56,'pipe' if k else 'slate')
     for n in (13.5,25.61):
      P(n*d,u+(.4 if n<20 else 2.7),z*(1 if n<20 else 1.14)-1,1.27,1.37,2.15,'dark',.39,.119,'edge')
    self.tube((d*12,y,z),(d*27,y+11,z*1.13),.369,'edge')
    self.tube((d*19,y+1,z),(d*19,y+5,-z),.503,'pipe')
    self.tube((d*19,y+1,z),(d*23,y-1,z),.28,'ochre')
    for t in range(2):
     self.tube((d*11,y+4+t*.59,z-.73),(d*28,y+8+t*.59,z*1.14-.8),.211,'tarnish' if not t else 'pipe')
   for x in (13.7,25.6):
    self.tube((d*x,-69.3,side*9.31),(d*x,-37,side*10.59),.36,'pipe')
    for j in range(5):P(d*x,-64+5.6*j,side*(9.38+j*.201)-.49,.61,.36,1.03,'alloy',.25,.079,'pipe')
  for j in range(6+self.t):
   y=-21+j*5.26;x=18+j*2.72;h=7+j*1.09;ww=1.11 if j%3 else 1.88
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
   self.grille(maps,x*d,-44.1,20.66,2.81,3.24,6)
  for x in [28,30,33,37]:
   P(d*x,-52,18.26,.72,9.88,2.47,'pipe',.48,.079,'alloy')
   for y in (-58,-51,-44):P(d*x,y,20.64,.95,.55,.275,'dark',.22,.063,'edge')
  for y in [-63,-40]:
   self.pipe([(d*16,y,14),(d*22,y,20.82),(d*29,y,21.2),(d*44,y,20.84),(d*54,y+4,14.17)],.38,'tarnish')
  F=frame((51*d,-60,12.1),X,Z,-Y)
  self.lathe(F,[(-7,6,'dark'),(1.5,6.42,'slate'),(2,5.94,'edge'),(2.2,5.42,'dark'),(2.14,4.61,'tarnish'),(1.83,3.98,'gap'),(2.81,3.47,'pipe')],32,'slate')
  for u in [-1,1]:
   self.pipe([(51*d,-60,11+u*3),(60*d,-54,9+u*3),(67*d,-44,8+u*3),(76*d,-29,u*3),(80*d,-14,-2+u*3)],.97,'graphite')
   for j in range(3):
    P(d*(63+j*5),-48+j*8,5+u*3-j*2,2.81,3.37,3.71,'slate',.86,.157,'edge')
 def nightshift(self):
  P=self.panel
  for d in [-1,1]:
   F=frame((d*27,10,2.5),Y,Z,d*X)
   P(0,4.29,-3.81,8.51,.53,5.63,'graphite',.34,.116,'pipe',F)
   self.slot(F,-2.56,4.31,1.79,3.72,.196,'warm')
   for j in range(11):
    y=-.49+j*.96
    P(y-4.1,3.71,.45,.083,.35,1.53,'pipe',.061,.033,'edge',F)
   for j in range(3):
    self.pipe([(d*(23+j*.62),18.5,4.9),(d*(24+j*.62),21.5,5.82),(d*(21+j*.62),32,5.04),(d*(17+j*.62),43,2.01)],.212,'pipe' if j else 'bronze')
