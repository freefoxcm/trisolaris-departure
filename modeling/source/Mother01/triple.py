import bpy as b,bmesh,sys,numpy as np,math,random
from math import sin,cos,pi,tau
from mathutils import Vector as V, Matrix
from pathlib import Path
D=Path(__file__).resolve().parent;s=b.context.scene;o=s.objects['Mothership'];m=o.data
s.frame_set(268)
root=b.data.collections['00  /  中央航空甲板']
liftgroup=b.data.collections['01  /  升降台 · 选中后 G Z']
hold=b.data.collections['02  /  机库和井道'];light=b.data.collections['03  /  机库照明']
flank=b.data.collections['04  /  两舷外观件'];shots=b.data.collections['05  /  检查机位']
main=next(a for a in liftgroup.objects if a.name.startswith('L01'))
src=(D/'bay.py').read_text(encoding='utf8')
exec(src[src.index('R=random'):src.index("run('bay_interior.py')")])
# Annular surface from two concentric closed boundaries, sides and bottom
def annulus(y,ri,ro,bottom,top,k,rect=None,N=96):
 off=len(g.v)
 for z0 in (bottom,top):
  for j in range(N):
   a=tau*j/N;c=cos(a);d=sin(a)
   r=ro if rect==None else 1/max(abs(c)/rect[0],abs(d)/rect[1])
   g.v.extend([(ri*c,y+ri*d,z0),(r*c,y+r*d,z0)])
 for j in range(N):
  i=off+2*j;t=off+2*((j+1)%N);dz=2*N
  g.f.extend([(i,t,t+1,i+1),(i+dz,i+1+dz,t+1+dz,t+dz),(i+1,t+1,t+1+dz,i+1+dz),(t,i,i+dz,t+dz)])
  g.k.extend([k]*4);g.sm.extend([False,False,rect is None,True])
def disc(y,r,za,zb,k,n=96):line((0,y,za),(0,y,zb),r,k,n)
def tangential(y,t,r,z,w,d,h,k):
 c,s0=cos(t),sin(t)
 g.loft([[(c*(r+dx)-s0*dy,y+s0*(r+dx)+c*dy,zz) for dx,dy in corners(w,d,.102)] for zz in [z-h*.5,z+h*.5]],k)
def shift_object(item):
 item['位置控制']='Z 位置 72 m 为甲板，30 m 为机库。单独选择后可用 G Z。'
 item['行程（米）']=42.0;item['直径（米）']=60.0
 item.lock_location=(True,True,False);item.lock_rotation=(True,True,True);item.lock_scale=(True,True,True)
 r=item.constraints.new('LIMIT_LOCATION');r.name='独立升降 · 机库 30 m 至甲板 72 m';r.owner_space='LOCAL';r.use_min_z=r.use_max_z=True;r.min_z=30;r.max_z=72;r.use_transform_limit=True
for di in [1,-1]:
 y0=451+di*110
 name='L02 · 前圆台' if di>0 else 'L03 · 后圆台'
 ships=liftgroup
 disc(0,29.33,-4.34,-.62,iron)
 disc(0,29.96,-1.18,-.24,steel)
 disc(0,29.86,-.38,-.096,rub)
 disc(0,29.73,-.168,0,26)
 annulus(0,28.08,29.89,-.21,.014,ash)
 annulus(0,26.42,26.58,-.003,.019,steel)
 annulus(0,20.68,21.48,-.015,.029,mark)
 annulus(0,17.09,17.35,-.007,.025,19)
 annulus(0,1.32,3.61,-.007,.042,red)
 for k in range(3):
  t=tau*k/3
  for v in [-1,1]:
   tick((11.2*cos(t),11.2*sin(t),-.003),(4.81*cos(t)-v*4.8*sin(t),4.81*sin(t)+v*4.8*cos(t),0),1.96,.044,mark)
 for j in range(24):
  t=tau*j/24
  band(0,0,-.001,27,27.51,t+.033,t+.224,.032,paint if j%3 else mark,4)
  tangential(0,t,28.96,.023,1.35,4.82,.073,iron)
  tangential(0,t,28.96,.066,.87,3.91,.056,ice if not j%6 else fog)
  for da in [-.088,.088]:
   x=28.94*cos(t+da);y=28.94*sin(t+da)
   line((x,y,.012),(x,y,.087),.131,steel,8)
  if j%2:
   tangential(0,t,24.56,.012,1.05,2.34,.056,iron)
   tangential(0,t,24.56,.049,.53,1.87,.039,steel)
 for j in [-1,1]:
  for x in [-7.4,7.4]:
   tick((x,j*12.5,-.01),(x,j*17,0),.15,.023,25)
  for x in [-15,0,15]:
   box(x,0,-4.65,1.47,46.5 if x else 54,1.26,ash,.2)
  for k in range(24):
   x=j*U(11.5,15.12);y=U(-12,10)
   tick((x,y,.003),(x+U(-.3,.2),y+U(.4,3.33),0),U(.033,.16),.01,38)
 # Low-contrast stencil outside the original circular mark.
 for u,v in enumerate(name[:3]):stroke(-4.21+u*3.13,-25.61,-.001,v,2.1,3.17,.39,mark)
 for dx in (-1,1):
  for dy in (-1,1):
   a=math.atan2(dy*.5,dx*.866025)
   tangential(0,a,28.92,-2.71,1.79,3.92,3.23,steel)
   tangential(0,a,29.58,-2.78,.53,3.53,2.24,ash)
 item=g.end(name+' [Z 30–72 m]',.015)
 item.location=(0,y0,72);shift_object(item)
 ships=hold
 # A continuous ring returns the ceiling to the edge of the cut, leaving a circular throat.
 annulus(y0,30.86,31.74,58.23,72.016,iron)
 annulus(y0,30.85,33.07,71.91,72.084,ash)
 annulus(y0,30.82,31.03,72.064,72.141,steel)
 annulus(y0,30.87,32.1,17.87,29.97,iron)
 annulus(y0,30.82,32.03,29.78,30.011,steel)
 annulus(y0,30.055,30.98,29.34,29.986,al)
 annulus(y0,30.055,30.46,29.941,30.006,iron)
 for j in range(32):
  t=j*tau/32
  band(0,y0,72.061,31.27,32.88,t+.006,t+.189,.097,74 if j%2 else fog,4)
  if j%4:
   for u in range(3):tangential(y0,t+.037+.058*u,32,72.163,.94,.84,.079,paint)
  else:tangential(y0,t+.098,32,72.171,.88,3.84,.093,ice)
  tangential(y0,t,30.95,64.84,.39,5.84,11.12,ash)
  tangential(y0,t,30.72,65.22,.22,5.16,8.26,iron)
  for dz in [62.21,66.11,68.31]:
   tangential(y0,t,30.58,dz,.14,4.82,.38,warm if j%4==0 and dz==66.11 else steel)
 # Rails are recessed into the well wall at four quadrants, with open passage along centre.
 for dx in (-1,1):
  for dy in (-1,1):
   a=math.atan2(.5*dy,.866025*dx)
   tangential(y0,a,32.89,44.42,4.74,5.43,54.94,iron)
   for dt in [-.052,.052]:
    tangential(y0,a+dt,30.9,44.9,.58,.64,53.18,al)
   for u in range(21):
    tangential(y0,a,30.78,27+u*1.94,.31,2.17,.76,ash)
   for z0 in [21,34,48,56]:
    tangential(y0,a,33.63,z0,5.13,6.43,1.14,fog)
   tangential(y0,a,32.71,72.09,3.51,5.24,.46,iron)
   tangential(y0,a,32.71,72.33,2.98,4.56,.25,74)
   for dt in [-.031,0,.031]:tangential(y0,a+dt,32.71,72.48,1.91,.47,.19,steel)
   area('圆台 / 井壁洗光',(28.38*dx,y0+15*dy,56.42),(13*dx,y0+6*dy,30),3.8,.87,2330,(.48,.71,1))
 g.end(name+' / 导向柱与固定口沿',.026)
 # Engineered full-depth pit and machined opening. The floor is one ring, never a disc across the shaft.
 annulus(y0,30.86,0,17.85,29.76,iron,(39,39))
 annulus(y0,31.16,0,29.69,30,26,(39,39))
 annulus(y0,31.16,0,58.35,59.35,iron,(39,39))
 annulus(y0,31.81,32.16,29.978,30.036,och)
 for j in range(12):
  band(0,y0,29.993,33.03,33.26,tau*j/12+.028,tau*(j+1)/12-.03,.044,mark,8)
 for u in [-1,1]:
  # Fill from the edge of the square ring to the existing walkways, reaching the far end walls.
  slab(42.44*u,y0,6.96,78.19,17.9,30,26)
  slab(42.7*u,y0,7.52,78.22,58.34,59.3,iron)
  slab(50*u,y0+di*27,9.8,37,17.9,30,26)
  slab(50.71*u,y0+di*27,10.44,37,58.34,59.37,iron)
  box(55.14*u,y0+di*27.06,39.1,1.69,37.3,42.06,ash)
  box(80.78*u,451+di*101.24,39,52.42,2.44,42,ash)
  for k in range(6):
   slab(40.42*u,y0+(k-2.5)*11, .41,7.1,29.98,30.039,paint)
  for y in [y0-25,y0,y0+25]:
   box(43.3*u,y,57.39,12.6,1.64,2.14,ash,.37)
   box(43.3*u,y,56.24,10.61,.94,.31,warm if y==y0 else ice,.1)
   area('圆台 / 侧廊灯',(42*u,y,55.88),(39*u,y,30.0),8,1.11,6450,(.62,.79,1) if y!=y0 else (1,.61,.36))
  for j in range(3):
   yy=y0+di*(14.5+j*11.6)
   box(54.2*u,yy,42.9,1.13,11.28,27.2,fog,.52)
   box(53.47*u,yy,42,1.07,9.81,19.9,iron,.44)
   box(52.92*u,yy,41,.56,9.34,16.78,ash)
   for z in [35,38,41,44,47]:box(52.49*u,yy,z,.44,8.47,.48,steel)
   box(52.34*u,yy,50.4,1.22,7.81,.79,ice if j==1 else warm)
 slab(0,y0+di*42.56,91.81,7.19,17.9,30,26)
 slab(0,y0+di*42.56,94.17,7.19,58.36,59.57,iron)
 slab(0,y0+di*27,110.91,37.6,16.23,18.17,iron)
 box(0,y0+di*45.24,39,111.58,2.44,42,ash)
 # Return the interrupted inter-deck transfer strip at the main platform.
 slab(0,y0-di*40.56,91.6,3.25,17.87,30,26)
 slab(0,y0-di*42.01,79.97,1.78,29.3,29.992,steel,.19)
 slab(0,y0-di*42.61,79.97,.57,29.96,30.008,iron,.083)
 for k in range(8):slab((k-3.5)*10.1,y0-di*39.6,6.11,.5,29.93,30.04,paint)
 for z in [51,51.9]:
  line((-50,y0+36*di,z),(50,y0+36*di,z),.21,cu if z>51 else ash)
 g.end(name+' / 扩展机库、地坪与廊灯',.043)
def build_part(fname):
 exec(compile((D/fname).read_text(encoding='utf8'),str(D/fname),'exec'),globals())
build_part('triple_trim.py')
