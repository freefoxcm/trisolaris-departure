# Main parabolic antenna and feed horn
p=V((2,14,-30));a,d,h=basis((.37,1,.31));r=6.4
def dishpos(q,l,k):return p+(a*cos(q)+d*sin(q))*l+h*k
def rail(q,l,rr,zz,th,m,amount=2):
 def row(t):
  return [dishpos(t,rr+th*cos(j*tau/10),zz+th*sin(j*tau/10)) for j in range(9,-1,-1)]
 w=[q+(l-q)*i/8 for i in range(9)]
 if m in (feed,bay):beamline([row(t) for t in w],[amount*t/tau for t in w],m)
 else:B.loft([row(t) for t in w],m,True)
for i in range(24):
 t=i*tau/24;u=(i+1)*tau/24
 rail(t+.003,u-.003,6.28,1.94,.184,dark)
 rail(t+.009,u-.009,6.33,2.083,.083,feed)
 rail(t+.004,u-.004,6.13,1.93,.043,silver)
 rail(t+.007,u-.007,5.686,1.621,.042,steel)
 k=a*cos(t)+d*sin(t);w=h.cross(k)
 box(dishpos(t,6.279,1.975),(.42,.202,.412),steel,.041,(k,w,h))
 for l in [5.91,6.25]:
  pos=dishpos(t,l,1.98)
  rod(pos-h*.58,pos+h*.235,.072,black,10);rod(pos+h*.23,pos+h*.27,.049,silver,6)
 if i%3==1:
  for j in range(5):
   c=t+.036+j*.026;v=dishpos(c,5.937,1.78)
   rod(v-.1*k,v+.123*k,.025,rust if i%2 else ice)
 if i%6==0:
  for dw in [-.19,.19]:
   pos=dishpos(t,5.47,1.61)+w*dw
   rod(pos-h*.21,pos+h*.26,.083,dark);rod(pos+h*.26,pos+h*.319,.074,silver,6)
  path([dishpos(t,5.45,1.69)+w*.122,p+h*4.17+w*.13],.035,gold)
for i in range(3):
 z=4.3+i*.14;hoop(p+z*h,h,.464,.053,steel)
for i in range(6):
 t=i*tau/6;u=(i+1)*tau/6
 rail(t+.045,u-.045,.539,4.198,.054,feed,1)
 rail(t+.013,u-.013,.775,.849,.041,feed,1)
B.save('高增益碟 / 饋源微调、锁片与相位环',deck,.009)
line('光路 C / 抛物面天线 · 同步环')
# Reshape the loose pair around the forward lock from the original manufacturing coordinates
cable=next(o for o in s.objects if o.name.startswith('舱外 / 维修平台'))
def old(t,k=0):
 return V((-18.6+6.76*t+sin(t*9)*.64,13.4+3.47*sin(t*pi)+k*.15,-31.4-3.61*sin(pi*t)-2.21*t+.14*sin(15*t)+.15*k))
def delta(t):return V((-.18*sin(pi*t)*sin(4*t),.55*sin(pi*t)**2-.69*sin(2*pi*t),1.79*sin(pi*t)+.69*sin(2*pi*t)))
def wire(t):return old(t)+delta(t)
# Move just the original conduit islands by their parametric endpoints.
vv=cable.data.vertices
import numpy as np
src=np.empty(len(vv)*3,dtype=np.float32);vv.foreach_get('co',src);src=src.reshape((-1,3))
a0=np.asarray(old(0))
def indexFor(k):
 start=np.where(np.linalg.norm(src-a0-np.asarray([0,.15*k,.15*k]),axis=1)<.095)[0]
 for num in start:
  if num+1312>len(src):continue
  if np.linalg.norm(src[num:num+8].mean(axis=0)-np.asarray(old(0,k)))<.00008 and np.linalg.norm(src[num+1304:num+1312].mean(axis=0)-np.asarray(old(1,k)))<.00008:return int(num)
 raise Exception('conduit')
for k in (0,1):
 i0=indexFor(k)
 for j in range(82):
  for l in range(2):src[i0+16*j+8*l:i0+16*j+8*l+8]+=np.asarray(delta((j+l)/82))
 for j,i in enumerate([6,26,52,76]):
  for l in range(2):
   offset=i0+1312+20*j+10*l;src[offset:offset+10]+=np.asarray(delta((i+l*2)/82))
vv.foreach_set('co',src.reshape(-1));cable.data.update()
for j in [12,34,60,74]:
 t=j/82;q=wire(t);w=(wire(t+.01)-wire(t-.01)).normalized()
 rod(q-w*.119+V((0,.072,.071)),q+w*.119+V((0,.072,.071)),.197,dark,16)
 rod(q-w*.044+V((0,.072,.071)),q+w*.044+V((0,.072,.071)),.203,silver,16)
 if j==60:
  end=V((-12.64,16.16,-34.84));rod(end,q,.051,steel);rod(end,end.lerp(q,.3),.098,yellow)
  hoop(end,X,.12,.049,steel,20)
# telemetry panels, milled pocket frames, fasteners and inspection lights
for x,z,w,y,num in [(-6.5,-31.64,1.43,12.21,7),(-18.82,-33.49,2.22,12.67,11)]:
 plate(x,y-.46,z,w+.32,1.39,1.89,steel,.18)
 plate(x,y+.26,z,w+.16,.18,1.75,black,.12)
 plate(x,y+.39,z+.21,w,.13,.9,pv,.094)
 for i in range(num):
  q=x-w*.416+i*w*.838/(num-1);k=.14+U(.09,.63)
  plate(q,y+.465,z-.128+k/2,.065,.05,k,C([warm,ice,blue,hot]),.02)
  plate(q,y+.441,z-.425,.059,.117,.092,C([red,black,silver,gold]))
 for l in [-1,1]:
  rod((x+w*l*.346,y+.36,z-.66),(x+w*l*.346,y+.526,z-.66),.084,steel)
  plate(x+w*l*.48,y+.4,z-.03,.05,.09,1.39,grey)
for z0,x0,x1,y in [(-27.35,-18.3,-6.91,13.26),(-36.36,-20.54,-5.03,16.28)]:
 plate((x0+x1)/2,y,z0,x1-x0,.42,.38,dark,.093)
 for i in range(22):
  l=x0+(x1-x0)*(i+.07)/22;u=x0+(x1-x0)*(i+.93)/22
  beamline([[(x,y1,z0+z) for y1,z in [(y+.161,-.076),(y+.244,-.076),(y+.244,.076),(y+.161,.076)]] for x in [l,u]],[x/10.8 for x in [l,u]],bay)
  if i%3==0:plate(l,y+.227,z0,.066,.11,.327,steel,.021)
 for i in [0,1]:
  x=(x0,x1)[i];plate(x,y-.74,z0,.45,1.98,.58,steel,.114)
  rod((x,y+.16,z0),(x,y+.31,z0),.143,silver,8)
# Machined rails, guide fingers and heat blankets across the starboard service riser
for x in [-8.28,-17.72]:
 for z in [-28.95,-32.15,-35]:
  for u in (-.11,.11):
   rod((x+u,11.72,z-.39),(x+u,12.76,z+.24),.07,steel)
  plate(x,12.66,z+.18,.48,.27,.29,dark,.05)
for j in range(3):
 x=-5.7+j*.29;z=-33.48
 path([(x,11.17,z-2.11),(x,12.84,z-1.6),(x-.74,12.84,z-.69),(x-.74,12.46,z-.3)],.074,C([gold,dark,silver]))
for k in range(2):
 x=-6.64+k*1.1
 def foil(u,v):
  return V((x+u*1.03,11.72+.126*sin(u*pi)*sin(v*pi)+.019*sin(41*u+8*v)*sin(10*v+3*u)+.027*sin(53*v+2*u),-30.3+v*1.83))
 for i in range(18):
  def fold(j):
   p=foil(i/18,j/30);q=foil((i+1)/18,j/30)
   return [p-Y*.28,q-Y*.28,q,p]
  B.loft([fold(j) for j in range(31)],gold)
 for u in (0,1):rod(foil(u,0),foil(u,1),.041,steel)
 for v in (0,1):rod(foil(0,v),foil(1,v),.04,black)
B.save('舱门 / 线夹、遥测面板及褶皱隔热箔',deck,.008)
line('光路 D / 舱口 · 数据链')
