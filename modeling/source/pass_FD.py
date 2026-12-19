picks=[19,20,21]
class FinishingFore(Raked):
 def design(self):
  super().design()
  if not self.freight:
   self.tip=t=78.6 if self.v==4 else 77.3
   self.B=w=10.78 if self.v==4 else 12.73
   self.end=h=3.38 if self.v==4 else 3.18
   self.start=53.89 if self.v==4 else 56.33
   self.courses=[(14.7,13.4,7.5),(25.63,18.17,9.46),(37.4,21.13,10.77),(49.71,21.37,10.82),(66.45,18.75,6.99),(t-3.35,w+3.2,h+1.38),(t-.88,w+1,h+.51),(t,w,h)]
   self.cross=[(0,1),(.489,1),(.516,.989),(.811,.806),(.961,.43),(.986,.28),(1,.15),(.992,.107),(.976,.067),(.976,-.11),(.994,-.145),(1,-.193),(.951,-.51),(.722,-.892),(.443,-.975),(0,-.975)]
 def visor(self):
  if self.freight:return super().visor()
  P=self.panel;tip=self.tip;w=self.B;h=self.end
  def front(x,z,u):return (x,tip+u,-z)
  P(0,.09,-.17,.873*w,.684*h,.307,9,.951,.061,25,axis=front)
  P(0,.09,.078,.808*w,.561*h,.133,27,.767,.041,9,axis=front)
  for d in (-1,1):
   P(.647*w*d,.09,.182,.079*w,.104,.091,28,.09,.021,axis=front)
   P(.345*w*d,-.511,.194,.161*w,.312,.084,25,.16,.024,9,axis=front)
 def detail(self):
  if self.freight:
   super().detail()
   self.shoulder()
   return
  s=self.start;tip=self.tip
  for d in (-1,1):
   for a,c,m in [(43.12,49.44,self.titan),(50.05,s-.16,self.lip),(s+.11,s+3.01,self.ox),(s+3.24,65.97,self.titan),(66.65,tip-3.88,self.lip)]:
    self.panelrun(d,.019,.473,a,c,m,.05,.171)
   for a,c,m in [(46.,s-1.1,self.titan),(s-.98,s+3.17,self.porcelain),(s+3.3,65.92,self.lip),(66.74,tip-4.,self.porcelain)]:
    self.panelrun(d,.54,.779,a,c,m,.065,.182)
   self.panelrun(d,.217,.421,66.88,tip-4.61,9,.044,.251)
   for j in range(3):
    a=67.38+1.44*j
    self.panelrun(d,.25,.384,a,a+.77,25,.042,.312)
   # Broad swept wing roots carry the bevel through the neck, without a continuous belt.
   rows=[]
   for y,x,z,r,k in [(19.,13.8,5.64,7.18,-4.7),(34,21.82,8.63,11.84,-6.66),(43.4,22.87,8.58,12.33,-7.34),(52.74,22.18,7.26,12.93,-7.1),(64.6,19.13,4.81,13.27,-5.81),(69.44,15.9,2.14,11.31,-4.32)]:
    vals=[(r,z-.23),(x-4.32,z),(x-.43,z-2.51),(x,z-2.97),(x,k+1.37),(x-1.55,k),(r,k+.12)]
    row=[(d*u,y,v) for u,v in vals]
    rows.append(row if d==1 else row[::-1])
   m=[8,self.lip,self.titan,25,9,self.titan,25]
   self.skin(rows,m if d>0 else m[:-1][::-1]+m[-1:])
   def side(u,y,h):return (d*(22.87-(y-43.4)*.69/9.34+h),y,-d*u)
   self.panel(0,48.17,-.21,3.75,4.25,.366,self.titan,.94,.071,9,axis=side)
   self.panel(0,48.17,.112,3.24,3.77,.163,25,.78,.041,9,axis=side)
   for j in range(3):
    self.panel(-d*1.6,46.09+1.87*j,.231,.19,.549,.118,28,.12,.032,9,axis=side)
  # Rake and sweep the entire forebody, including glazing, access leaves and rim.
  for f in self.bm.faces:
   if self.zone not in f.verts[0][self.layer]:continue
   q=f.calc_center_median()
   if f.material_index==self.ox and abs(q.x)>self.at(q.y)[0]*.505:f.material_index=self.porcelain
   if f.material_index==34 and abs(q.x)>13:f.material_index=25
   if abs(q.x)>18.9 and q.z<4 and q.y<52 and f.material_index in (0,8,16,17,24,25,34):f.material_index=self.titan
   if q.y>63 and q.z>3. and f.material_index==self.lip and q.x<0:f.material_index=self.titan
  for v in self.bm.verts:
   if self.zone not in v[self.layer]:continue
   x,y,z=v.co
   t=max(0.,min(1.,(y-42.)/33.))
   v.co.y-=t*(.87*z+1.31)
 def shoulder(self):
  P=self.panel
  for d in (-1,1):
   # Recessed interface at the cargo bulkhead, with a separate maintenance cover.
   def axis(u,v,h):
    return (d*(43.31-(v-54.02)*.17/6.72+h),v,-d*u+.26)
   P(.0,57.51,-.219,10.37,3.02,.352,9,.83,.089,25,axis=axis)
   for u,hw,m in [(-6.18,3.76,self.titan),(1.11,3.33,self.lip),(7.11,2.34,self.titan)]:
    P(u,57.51,.103,hw,2.72,.195,m,.67,.059,25,axis=axis)
   for k in (-1,1):
    P(k*5.,57.49,.262,.323,1.96,.137,3,.16,.038,9,axis=axis)
   # Matte outer flange joining the old rail above and below the inset.
   for k in (-1,1):
    self.spine([(y,x*d,z*k,r,h) for y,x,z,r,h in [(46.9,36.12,12.14,3.63,1.75),(53.29,38.61,12.41,4.64,2.14),(60.8,38.13,12.78,4.62,2.11),(69.,36.64,12.46,4.49,1.92),(77.49,34.26,11.13,4.05,1.62),(83.,30.21,9.47,3.71,1.49)]],self.titan,.54,9)
   # Scale the previously simple hatch into two fitted leaves.
   def cheek(u,v,h):return (d*(42.53-(v-65)*2.96/12.52+h),v,-d*u)
   for k in (-1,1):
    P(k*4.49+.48,69.21,.57,2.89,1.778,.102,25,.431,.032,9,axis=cheek)
    P(k*4.49+.48,69.21,.642,2.64,1.51,.092,self.titan,.39,.028,9,axis=cheek)
   for v in (66.92,72.85):
    for u in (-7.33,8.51):P(u,v,.455,.32,.28,.138,9,.161,.033,25,axis=cheek)
  # Soften the leading crease, allow the lower lip to project past the door.
  inv=self.ax.inverted()
  for v in self.bm.verts:
   if self.zone not in v[self.layer]:continue
   q=inv@v.co
   q.y-=max(0,min(1,(q.y-91)/13))*(.396*q.z+.078*abs(q.x))
   v.co=self.ax@q
for fi in (18,19,20):FinishingFore(fi).build()
s['修订说明']='三体舰队 · 09、10、18、19 号补给舰与 20、21 号预警舰前舱改造。'
# end FD
