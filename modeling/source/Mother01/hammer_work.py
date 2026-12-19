def patch(p,q,r,t,x,X,k,cut=.03):
 # UV coordinates for asymmetric hull cladding
 p,q,r,t=map(V,(p,q,r,t));n=(q-p).cross(t-p).normalized()
 def interp(u,v,d):return p.lerp(q,u).lerp(t.lerp(r,u),v)+n*d
 g.loft([[interp(.5+u,.5+v,d) for u,v in corners(.997,.985,cut)] for d in (x,X)],k)
def pad(x,y,z,w,h,k,dx=1,c=.42):
 poly(x,x+dx,[(y+u,z+v) for u,v in corners(w,h,c)],k)
def shutter(x,y,z,w,h,ang=0):
 pad(x-1,y,z,w,h,iron,2.3,1.3)
 pad(x+1.1,y,z,w-1.4,h-1.4,rub,.47)
 n=max(3,int((w-1)/1.38))
 for j in range(n):pad(x+1.3,y+(w-2)*((j+.5)/n-.5),z,.54,h-2.2,C([ash,slate,ash]),U(.7,1.45),.1)
def cell(x,y,z,w,h,win=False):
 pad(x-2.4,y,z,w,h,rub,2.85,.85)
 pad(x+.28,y,z,w-.69,h-.6,C([ash,slate,slate,fog]),U(.74,1.33))
 if win:
  pad(x+1,y,z,w-.9,2.4,iron,1.24)
  for i in range(int(w/2.4)-1):
   pad(x+2.12,y-w/2+2+i*2.4,z,1.64,1.06,C([warm,ice,warm,ash]),.21,.12)
 else:
  pad(x+1,y-w*.11,z+.55,w*.56,h*.45,C([ash,iron,clay]),.8)
  pad(x+1,y+w*.3,z-.24,.72,h*.78,al,1.2,.1)
  pad(x+.9,y-w*.3,z-h*.32,1.55,.37,C([fog,pearl,red]),.86,.09)
# mechanical trench, wrap local structures along the changing beam
waist=[(193,245,22),(262,299,40),(341,307,45),(514,307,43),(614,288,40),(681,257.5,22)]
for (a,x,h),(c,X,H) in zip(waist,waist[1:]):
 slope=(X-x)/(c-a)
 start=len(g.v)
 def xf(y):return x+(y-a)*slope
 n=round((c-a)/25)
 for i in range(n):
  w=(c-a)/n;y=a+w*(i+.5)
  ht=h+(H-h)*(i+.5)/n;z=-36
  off=U(1,5)
  pad(-8,y,z,w-1,ht+4,ash,off+8,2.6)
  pad(off-.32,y,z,w-2,ht-1,rub,1.35,1)
  mode=C([0,1,1,2,2,3]) if i else 0
  if mode==0:
   for j in range(4):
    xx=off+2;yy=y+(j-1.5)*(w-5)/4
    line((xx,yy,z-ht*.46),(xx,yy,z+ht*.46),2.16,C([slate,ash,ash,al]),12)
    for t in [-.35,-.18,.23,.31]:
     line((xx,yy,z+ht*t),(xx,yy,z+ht*t+1.26),2.48,C([ash,al,iron]),12)
  elif mode==1:
   shutter(off+.8,y,z+ht*.14,w-4,ht*.53)
   cell(off+1,y,z-ht*.27,w-5,ht*.23,True)
  else:
   for j in range(3):
    cell(off+.7,y+U(-.6,.6),z+(j-1)*ht*.29,w-U(3,6),ht*.27,j==2 and mode==2)
  pad(-1,y-w/2,z,3.3,ht+5,slate,13,.45)
  if i%3==1:
   splice(8.4,12.7,(y-w*.45,z-ht*.47),(y+w*.45,z+ht*.47),3,ash)
   splice(12.3,13.2,(y-w*.45,z-ht*.47),(y+w*.45,z+ht*.47),1,al)
  for d in [-1,1]:
   pad(-6,y,z+d*ht*.52,w-.4,3.35,ash,18)
   pad(11.4,y,z+d*ht*.52,w-1,1.05,C([fog,slate,al]),1)
  if ht>34:
   for j in range(3):
    pad(10,y-3.75+j*3.75,z+ht*.51,2.82,.59,C([ice,warm,ash,ash]),2.89,.13)
 for j in range(4):
  z=-38+j*2.1+(6 if n>3 else -3)
  pipe([(5,a+.41,z),(12,a+4,z),(12,c-8,z),(5,c-4,z-4)],.82 if j!=2 else .53,[slate,al,cu,ash][j])
 for y in np.arange(a+6,c-5,12):
  pad(6,y,z-3,1.16,9.8,slate,7.4)
 for j in range(start,len(g.v)):
  u,v,t=g.v[j];g.v[j]=(u+xf(v),v,t)
finish('检修廊 · 梁架与设备',.094)
# Upper plated hull, true axial panels and relief markings on all facets
rows=[(166,226,3,32,14,4),(244,261,17,88,42,11),(343,297,27,92,51,16),(522,295,27,97,54,16),(632,270,19,94,39,12),(712,246,9,60,21,6)]
for j,(r0,r1) in enumerate(zip(rows,rows[1:])):
 def path(row):
  y,x,z,w,h,c=row
  return [V(pt) for pt in [(x+w/2,y,z-h/2+c),(x+w/2,y,z+h/2-c),(x+w/2-c,y,z+h/2),(x-w*.14,y,z+h/2)]]
 p0,p1=path(r0),path(r1)
 for bandi in range(3):
  def tile(a,c,l,h,X,k,base=-.45,cut=.035):
   def P(u,v):return p0[bandi].lerp(p1[bandi],u).lerp(p0[bandi+1].lerp(p1[bandi+1],u),v)
   patch(P(a,l),P(c,l),P(c,h),P(a,h),base,X,k,cut)
  n=[3,4,6,4,3][j]+(1 if bandi==1 else 0)
  for t in range(n):
   a,c=(t+.012)/n,(t+.988)/n;w=c-a
   tile(a,c,.009,.996,.37,ash)
   col=C([clay,clay,pearl,fog,clay]) if bandi<2 else C([slate,clay,fog])
   if t==1 and j==3:col=red
   tile(a+.006,c-.006,.022,.96,.97,col,.13)
   if j in [1,2,3]:
    mode=R.randrange(5)
    if mode==0 or (t==2 and bandi==0):
     tile(a+w*.13,c-w*.16,.19,.77,1.52,iron,.81)
     for i in range(10):
      d=a+w*(.15+i*.067)
      tile(d,d+w*.027,.22,.76,2,slate,1.32)
    elif mode==1:
     tile(a+w*.12,c-w*.14,.16,.81,1.24,ash,.8)
     tile(a+w*.14,c-w*.16,.2,.77,1.51,fog,1.09)
     tile(a+w*.2,a+w*.32,.34,.42,1.64,pearl,1.3)
    else:
     for u in (.09,.66):
      tile(a+w*u,a+w*(u+.17),.1,.137,1.21,ash,.81)
     tile(a+w*.31,a+w*.33,.77,.93,1.29,iron,.85)
     tile(a+w*.36,a+w*.38,.77,.93,1.29,iron,.85)
finish('分段肩甲 · 散热格栅',.057)
# Rear stepped returns, vanes, bottom spurs
for x in (184,215):
 a=V((x,179,-60));d=V((x,289,-306))
 strut(a,d,12,14,iron,2)
 for i in range(12):
  p=a.lerp(d,i/12);q=a.lerp(d,(i+.93)/12)
  strut(p,q,13.7,15,C([ash,slate,slate,fog]),2)
  strut(p,p.lerp(q,.19),14.7,17,al if i%3==0 else iron,2)
for i in range(8):
 p=V((197,184,-66)).lerp(V((197,290,-305)),i/8)
 q=V((197,184,-66)).lerp(V((197,290,-305)),(i+.9)/8)
 strut(p,q,17,14,C([slate,ash,clay,trim]),2)
 strut(p+V((0,-7,0)),q+V((0,-7,0)),11,5,iron,1)
 for x in [191,203]:
  line((x,p.y-9,p.z),(x,q.y-9,q.z),1.4,ash,12)
for x in [197,218]:
 box(x,321,-317,16,38,12,iron,4)
 box(x,321,-323,13,32,3,slate,2)
 for y in (311,322,332):box(x,y,-325,11,5,1.44,ash,1)
for i in range(10):
 u=i/10
 for x in (142,165):
  a=V((x,412,-282)).lerp(V((x-14,562,-306)),u)
  d=a+V((-1.1,13.6,-2.2))
  strut(a,d,21,8,C([ash,slate,clay]),1)
finish('后脊 · 整流片',.22)
run('hammer_skin.py')
