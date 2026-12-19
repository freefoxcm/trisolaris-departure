selection=["escort","aft","wide"]
class Fold(Yard):
 def skin(self,rows,m,edge=None):
  # Individual polygon courses run across the entire beam.
  last=None
  for k,row in enumerate(rows):
   vs=[self.vertex(x) for x in row]
   if last:
    for i in range(len(vs)):
     slot=m[i-1] if isinstance(m,list) else m
     self.face((last[i-1],last[i],vs[i],vs[i-1]),edge if edge is not None and k in (1,len(rows)-1) else slot)
   else:self.face(vs[::-1],9)
   last=vs
  self.face(last,9)
 def hull(self,stations,m,lip=8):
  rows=[]
  for y,w,top,low in stations:
   h=top-low
   half=[(0,top+.042*h),(.41*w,top),(.76*w,top-.069*h),(.971*w,top-.251*h),(w,top-.311*h),(w,low+.41*h),(.95*w,low+.31*h),(.66*w,low+.073*h),(.41*w,low),(0,low-.035*h)]
   rows.append([(u,y,v) for u,v in half]+[(-u,y,v) for u,v in half[-2:0:-1]])
  self.skin(rows,[m,m,lip,0,25,9,8,25,9,9,25,8,9,25,0,lip,m,m])
 def cuff(self,x,y,z,r,side,depth,slot=24):
  # Match a round opening to a chamfered octagonal socket.
  rings=[]
  for t,w,h,flat in [(-.38,.887,.887,0),(-.804,.989,.989,.18),(-.827,1.14,1.12,.91),(-.734,1.192,1.16,1),(.05,1.218,1.218,1),(depth,1.46,1.57,1)]:
   row=[]
   for j in range(64):
    a=j*tau/64;u=cos(a);v=-sin(a)
    k=1+flat*(1/max(abs(u),abs(v),.632*(abs(u)+abs(v)))-1)
    row.append(self.vertex((x+r*k*u*w,y+t*r,z+r*k*v*h)))
   rings.append(row)
  for j in range(len(rings)):
   A=rings[j-1];C=rings[j]
   for h in range(64):
    self.face((A[h-1],A[h],C[h],C[h-1]),[9,25,21,8,slot,slot][j])
 def lid(self,xy,base,rise,mat,rim=9,bv=.2):
  # Convex XY footprint and a planar, sloping seat.
  if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(xy,xy[1:]+xy[:1]))<0:xy=xy[::-1]
  n=len(xy);center=sum((Vector(t) for t in xy),Vector((0,0)))/n
  ins=[]
  for j,pt in enumerate(xy):
   a=Vector(pt)-Vector(xy[j-1]);b=Vector(xy[(j+1)%n])-Vector(pt)
   u=Vector((-a.y,a.x)).normalized();v=Vector((-b.y,b.x)).normalized()
   ins.append((u+v)/max(.43,1+u.dot(v)))
  self.shell([[(x+off.x*w,y+off.y*w,base(x+off.x*w,y+off.y*w)+h) for (x,y),off in zip(xy,ins)] for h,w in [(0,bv),(bv,0),(rise-bv,0),(rise,bv)]],mat,rim)
def escorts_shaped():
 for i in (1,2,3,4,10,11,12,13):
  p=Fold(i);P=p.panel;B=p.spine
  typ=(i-1)%4;offset=(0,1.2,-.6,.48)[typ]
  # Gather the former longitudinal rails into the raked prow and underbody.
  inv=p.ax.inverted()
  for vert in p.bm.verts:
   q=inv@vert.co
   if q.y>15:
    f=min(1.,(q.y-15)/64);f=f*f*(3-2*f)
    q.x*=1-.37*f;q.z*=1-.245*f
    vert.co=p.ax@q
  p.hull([(-99,29,8.87,-7.54),(-96,32.37,9.62,-8.16),(-81,34.1,10.43,-9.21),(-63,34.18,10.51,-10.14),(-29,32.44,9.69,-10.53),(-9,30.56,9.58,-11.5),(12,27.44,9.36,-11.71),(39,21.27,8.85,-10.64),(66,14.2,6.73,-7.81),(89,8.46,4.74,-5.44),(96+offset,6.18,3.62,-4.22),(98+offset,5.7,3.25,-3.9)],24,13)
  # Bridge the inner and outer bays with a stepped continuous upper and lower apron.
  for sgn in (-1,1):
   p.cuff(sgn*24,-116,1,6.2,sgn,3.37)
   p.cuff(sgn*9.36,-101,0,6.12,sgn,1.68)
   if typ in (0,3):p.cuff(sgn*31,-122,2,4.3,sgn,6.91,8)
   B([(y,sgn*x,z,w,h) for y,x,z,w,h in [(-116.86,24,1,6.91,7.31),(-115.64,24.12,1.03,7.62,7.82),(-106,24.18,.88,8.58,8.89),(-98,23.31,.58,10.33,9.7),(-83,21.1,.26,12.51,10.52),(-70,19,0,12,10)]],24,.62,9)
   # Cowl terminates before the recessed luminous plane.
   xy=[(sgn*x,y) for x,y in [(2,-104.72),(14.62,-104.72),(20.75,-117.42),(27.82,-117.42),(31.41,-104),(32.41,-87.6),(26.7,-80.4),(13.6,-75.4),(1.78,-83)]]
   p.lid(xy,lambda x,y:6.36+(y+117.42)*.066,3.73,24 if i%3 else 8,25,.43)
   lower=[(sgn*x,y) for x,y in [(1.62,-104.1),(15.4,-104.1),(20.85,-116.21),(28.5,-116.21),(32.37,-97.11),(29.92,-78.28),(3.21,-74.19)]]
   p.lid(lower,lambda x,y:-7.59-(y+116)*.107,3.14,25,8,.34)
   # Dorsal service deck with continuous folded shoulders.
   seat=lambda x,y:10.09+(y+117.42)*.066
   p.lid([(sgn*x,y) for x,y in [(18.86,-108.6),(26.88,-108.6),(30.26,-95.5),(29.1,-85.45),(20.94,-85.45),(15.48,-92.71)]],lambda x,y:seat(x,y)-.14,.58,41,9,.113)
   for j in range(5):
    yy=-102.19+j*2.34;half=3.65+j*.35
    p.lid([(sgn*x,y) for x,y in [(23-half,yy),(23+half,yy),(23+half+.21,yy+1.49),(23-half-.23,yy+1.49)]],lambda x,y:seat(x,y)+.37,.59,21 if j==0 else 24,8,.107)
   # Wrap a split upper and lower chine around the single bow.
   for a,bb in [(10,36.42),(37,64.7),(65.29,88.27)]:
    def pos(t):return 27.82-(t-10)*.247
    B([(t,sgn*(pos(t)-1.44),1.81-(t-10)*.009,2.48 if t not in (a,bb) else 2.13,2.09 if t not in (a,bb) else 1.9) for t in [a,a+.67,bb-.51,bb]],25,.55,21)
    B([(t,sgn*(pos(t)+.93),1.61,.25,.92) for t in (a+1.1,bb-1.26)],34,.37)
    for j in range(4 if a<50 else 2):
     t=a+3.28+j*3.16
     B([(u,sgn*(pos(u)+1.177),1.57,.127,.29) for u in [t,t+1.55]],28 if j!=1 else 3,.51)
  p.finish()
escorts_shaped()

def stern_view():
 c=b.data.cameras.new('Stern detail');ob=objects.new('Stern detail',c);s.collection.objects.link(ob);ob.parent=fleet
 off=Vector((103,-268,57));target=Vector((0,-50,0))
 ob.location=vessels[2].location+off;ob.rotation_euler=(target-off).to_track_quat('-Z','Y').to_euler()
 c.lens=49;c.clip_start=125;c.clip_end=6e7;c.dof.use_dof=True;c.dof.focus_distance=(target-off).length*S;c.dof.aperture_fstop=4
stern_view()
# end CS
