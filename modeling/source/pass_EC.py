picks=[2,5,13]
class Dovetail(Landing):
 def __init__(self,i):
  Fold.__init__(self,i)
  self.i=i;self.n=i+1;self.v=E_CHOICES.index(i);self.zone=1
  for attr,suffix in [('titan','缎面'),('porcelain','瓷釉'),('lip','倒角'),('ox','暗红')]:
   setattr(self,attr,next(j for j,m in enumerate(self.o.data.materials) if m.name.endswith('后甲板'+suffix)))
  bmesh.ops.delete(self.bm,geom=[v for v in self.bm.verts if self.zone in v[self.layer]],context='VERTS')
 def build(self):
  V=self.v
  self.z=z=[18.41,20.62,17.32,21.04][V]
  self.w=w=[24.6,25.84,22.39,23.78][V]
  self.a=a=[-54.,-51.,-57.,-47.][V]
  self.c=c=[-24.,-21.,-27.,-22.][V]
  self.stations=[(-76.81,12.0,10.7),(-71.34,17.4,12.32),(a-2.8,w-.78,z-.89),(a,w,z),(c,w,z),(c+3.3,w-1.44,z-.81),(-8.2,16.21,14.27),(-3.26,13.58,12.11),(-.66,11.19,10.18)]
  mark=a+[4.23,6.01,9.17,2.17][V]
  self.stations[4:4]=[(u,w,z) for u in [mark,mark+4.76,mark+6.09]]
  rows=[]
  for y,width,top in self.stations:
   # The double return underneath the machined rim forms a real shadow line.
   f=min(1.,(top-6)/9)
   side=[(0,top),(.541,top),(.567,top-.157),(.796,top-2.54*f),(.934,top-2.84*f),(.949,top-3.22*f),(.947,top-3.64*f),(.927,top-3.86*f),(.927,top-4.89*f),(.984,top-5.12*f),(1.16,11.34 if top>16 else top-4.76*f),(1.134,5.77),(.736,5.15),(0,5.12)]
   rows.append([(width*x,y,h) for x,h in side]+[(-width*x,y,h) for x,h in side[-2:0:-1]])
  m=[self.titan,self.lip,self.titan,8,0,9,25,34,25,9,24,9,25]
  self.skin(rows,m+m[::-1])
  # Material boundaries on the actual surface, including the folded shoulders.
  inv=self.ax.inverted()
  for f in self.bm.faces:
   if self.zone not in f.verts[0][self.layer]:continue
   y=(inv@f.calc_center_median()).y
   if mark<y<mark+6.09 and f.material_index in [self.lip,self.titan,8,0]:
    f.material_index=self.ox if y<mark+4.76 else self.porcelain
  self.mark=mark
  for d in (-1,1):
   B=self.spine
   width=[39.55,40.51,34.8,40.6][V]
   # A continuous transition between the narrower aft compartment and upper hull.
   B([(y,d*(outer-r),zt-h,r,h) for y,outer,zt,r,h in [
    (-101.4,31.85,6.46,6.48,5.55),(-94,33.07,8.16,8.11,6.68),
    (-88.5,35.02,8.2,9.24,8.21),(-78.23,width-2.13,8.9,11.75,8.65),
    (-67,width-.54,8.46,12.,7.97),(-53,width-1.25,8.31,12.1,7.17),
    (-38,width-3.92,7.42,11.5,6.46),(-23,width-7.44,6.76,12.39,5.39),
    (-9,28.,7.91,11.37,4.26),(3,23,7.63,10.03,3.5),(13.,22.7,8.14,7.,2.9)]],self.titan,.573,9)
   # Local stepped cheek under the dorsal skin, tapered to the existing deck at both ends.
   for k,(y,r,zt,zh) in enumerate([(-71,17.44,12.18,10.37),(a-2.8,w-.78,z-.89,11.91),(a,w,z,12.14),(c,w,z,12.14),(c+3.3,w-1.44,z-.81,11.94),(-8.2,16.21,14.27,10.71),(-2.6,13.58,12.11,10.11)]):
    if not k:cheeks=[]
    t=min(1.,(zt-6)/9)
    width2=min(width-4.45,r+(6.47 if k in (1,2,3,4) else 3.9))
    row=[(r*.845,zt-5.04*t),(r*.974,zt-5.04*t),(width2-.43,zh),(width2,zh-.45),(width2-.28,6.72),(r*.832,6.14)]
    cheeks.append([(d*x,y,h) for x,h in (row if d==1 else row[::-1])])
   self.skin(cheeks,[9,self.titan,self.lip,25,9,25] if d==1 else [9,25,self.lip,self.titan,9,25])
   for j in range(10):
    t=a+2.12+(c-a-6)*j/9
    B([(y,d*w*.93,z-4.39,.118,.19) for y in (t,t+1.19)],28 if (j+V)%4 else 3,.5)
   # Fairings flanking the rear ID panel.
   B([(y,d*x,h,hw,hh) for y,x,h,hw,hh in [(-95.1,22.7,7.61,5.31,2.17),(-89.4,24.8,7.72,7.41,2.99),(-81.3,26.43,7.73,8.26,3.74),(-71,25.,7.27,8.82,4.41),(-62.,22.3,6.6,6.3,3.13)]],8,.68,9)
   # A short sloping return closes the exposed rebate under the shoulder.
   def sx(y):return 35.81+(y+89.)*.255
   B([(y,d*(u-h),z0,h,g) for y,u,z0,h,g in [
    (-98,32.2,.41,6.28,6.27),(-93,34.79,.89,7.51,7.41),
    (-90.87,sx(-90.87),.98,7.74,8.91),(-88.2,sx(-88.2),1.16,8.55,9.0),
    (-77.2,sx(-77.2),1.15,8.95,9.15),(-73.1,39.05,1.24,8.21,8.89),
    (-69.18,38.24,1.14,8.36,8.14),(-66.1,37.31,.89,8.91,7.45)]],self.titan,.49,9)
   def flank(u,y,h):return (d*(sx(y)+h),y,-d*u+.73)
   P=self.panel
   P(0,-83.17,-.31,5.03,5.89,.47,9,1.72,.102,25,axis=flank)
   P(0,-83.17,.093,4.74,5.54,.261,self.lip,1.43,.071,9,axis=flank)
   P(0,-85.71,.29,4.41,.41,.108,self.ox,.27,.031,9,axis=flank)
   for k in (-1,1):
    P(k*3.28,-79.84,.29,.52,.54,.166,25,.33,.051,9,axis=flank)
  self.recess()
  self.clad()
  self.finish()
 def recess(self):
  inv=self.ax.inverted();drop=[]
  # Remove only complete islands on the old ledge. Keep the ID badge intact.
  bm=self.bm
  for u in bm.verts:u.tag=False
  for u in bm.verts:
   if u.tag or self.zone in u[self.layer] or 0 in u[self.layer]:continue
   q=inv@u.co
   if q.z<11 or q.y>-44 or q.y<-74 or abs(q.x)<20:continue
   todo=[u];vv=[]
   while todo:
    v=todo.pop()
    if v.tag:continue
    v.tag=True;vv.append(v)
    todo.extend(e.other_vert(v) for e in v.link_edges)
   xyz=[inv@v.co for v in vv]
   if len(vv)==32 and min(q.z for q in xyz)>11 and min(q.y for q in xyz)>-74 and max(q.y for q in xyz)<-45:drop.extend(vv)
  if drop:bmesh.ops.delete(bm,geom=drop,context='VERTS')
  P=self.panel
  for d in (-1,1):
   x=d*(30.9 if self.n==2 else 31.8)
   P(x,-61.85,11.48,4.76,6.63,.615,25,1.2,.113,9)
   P(x,-61.85,12.05,4.51,6.33,.127,34,.96,.031,25)
   for j in range(9):
    P(x,-67.02+j*1.292,12.14,3.87,.386,.15,self.titan if j!=self.v else 9,.17,.048,9)
   for offset,slot in [(-1,self.ox),(0,self.porcelain),(1,self.ox)]:
    P(x,-71.2+offset*1.34,11.07,5.26,.619,.532,slot,.23,.076,8)
 def clad(self):
  w,z,a,c,m=self.w,self.z,self.a,self.c,self.mark
  P=self.panel;v=self.v
  T=m+6.31
  # A dark rubber reveal, covered almost flush by two low cut aluminium access leaves.
  ca=(c-.72+T)*.5;H=(c-.72-T)*.5
  P(0,ca,z-.255,w*.49,H,.33,34,1.57,.056,9)
  x=w*.48
  mid=[-2.2,2.43,-4.15,.07][v]
  for d in (-1,1):
   hw=(x-d*mid)*.5
   P(mid+d*hw,ca,z+.028,hw-.098,H-.27,.176,self.lip if d==1 else self.titan,1.27,.06,25)
   for t in (ca-H+1.54,ca+H-1.54):
    P(d*(x-1.83),t,z+.166,.871,.24,.123,25,.121,.033,9)
   def plane(x,y,h):
    return (x,y,z-.157-(abs(x)-w*.567)*2.383/(w*.229)+h)
   ht=min(5.41,H-.61)
   P(d*w*.686,ca,-.213,w*.082,ht,.291,34,.67,.061,9,axis=plane)
   for j in range(7):
    P(d*w*.686,ca+(j-3)*ht*.272,.033,w*.071,ht*.064,.119,self.titan if j!=v else 9,.14,.046,9,axis=plane)
  # Broad rear ramp with small clamped tabs.
  def roof(x,y,h):return (x,y,z-.89+(y-a+2.8)*(z-.89-12.32)/(a-2.8+71.34)+h)
  pts=[(-7.,-69.21),(7.,-69.21),(w*.497,a-6.43),(w*.44,a-3.76),(-w*.44,a-3.76),(-w*.497,a-6.43)]
  self.lid(pts,lambda x,y:roof(x,y,-.109)[2],.365,25,9,.084)
  for d in (-1,1):
   pts=[(.124,-68.54),(6.81,-68.54),(w*.478,a-6.46),(w*.424,a-4.08),(.124,a-4.08)]
   self.lid([(x*d,y) for x,y in pts],lambda x,y:roof(x,y,.211)[2],.176,self.titan if v!=2 else self.lip,9,.048)
   for y in (-66.7,a-5.65):
    P(d*5.36,y,.331,.82,.29,.172,9,.16,.051,axis=roof)
for ei in (1,4,12):Dovetail(ei).build()
# end EC
