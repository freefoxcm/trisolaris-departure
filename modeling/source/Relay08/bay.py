# Service well in the forward pressure collar
def plate(x,y,z,w,d,h,m,r=0):
 box((x,y,z),(w,h,d),m,r,(X,Z,-Y))
def frame(x,y,z,w,h,r,t,dep,m):
 def oct(w,h,r):
  a=w/2;d=h/2
  return [(-a+r,-d),(a-r,-d),(a,-d+r),(a,d-r),(a-r,d),(-a+r,d),(-a,d-r),(-a,-d+r)]
 A=oct(w,h,r);B1=oct(w-2*t,h-2*t,max(.01,r-t*.6))
 rings=[]
 for (u,v),(l,q) in zip(A,B1):rings.append([(x+u,y-dep/2,z+v),(x+u,y+dep/2,z+v),(x+l,y+dep/2,z+q),(x+l,y-dep/2,z+q)])
 B.loft(rings+rings[:1],m,False,False)
cx=-13.5;cz=-32.35
plate(-11,8.5,-32,22,4,14,steel,2.3)
plate(-11,10.49,-32,20,.41,12.8,dark,1.34)
for i in range(3):
 for j in range(5):
  x=-19.2+3.84*j;z=-36.19+4.15*i
  plate(x,10.85,z,3.77,.46,4.08,C(skins),.21)
  for a in [-1,1]:
   for u in [-1,1]:rod((x+a*1.64,11.06,z+u*1.77),(x+a*1.64,11.13,z+u*1.77),.066,steel,8)
for w,h,y,r,t,d,m in [(9.3,10.6,11.31,1.75,.88,.91,grey),(8.17,9.5,11.83,1.49,.53,1.6,steel),(7.32,8.64,12.23,1.29,.43,2.13,black),(6.72,8.09,13.21,1.17,.53,1.29,ice),(5.93,7.25,13.51,1.04,.23,.83,rust),(5.47,6.79,12.66,.88,.21,2.3,dark),(5.07,6.39,12.48,.75,.15,2.32,silver),(4.82,6.13,12.08,.69,.17,1.86,black)]:
 frame(cx,y,cz,w,h,r,t,d,m)
plate(cx,11.17,cz,5,.12,6.7,steel,.67)
for i in range(5):
 x=cx+(i-2)*.9
 plate(x,11.33,cz,.85,.24,5.73,C([dark,steel,grey]),.08)
 for j in range(8):
  z=cz-2.3+j*.61
  plate(x,11.49,z,.73,.142,.52,C([dark,black,steel]),.075)
  plate(x-.17,11.574,z+.12,.26,.037,.054,C([warm,green,ice,dark,red]),.01)
for i in [-1,1]:
 plate(cx+2.1*i,12.08,cz,.3,1.79,5.2,steel)
 plate(cx+1.9*i,12.41,cz,.084,.31,4.48,hot)
 light('灯槽',(cx+i*1.79,12.56,cz),(-i,-.5,0),149,(1,.49,.2),.22,4)
for z in [-2.84,2.84]:plate(cx,12.52,cz+z,3.4,.62,.18,warm)
# retracted hatch, pockets and actuator
for z in [cz-3.53,cz+3.53]:
 plate(cx+2.16,14,z,9.27,.43,.34,steel,.06)
 rod((cx-2.24,14.24,z),(cx+6.7,14.24,z),.095,silver)
 for j in range(11):plate(cx-2+ .82*j,14.25,z,.14,.15,.3,black)
hx=cx+3.24
plate(hx,14,cz,5.2,.53,6.71,dark,.84);plate(hx,14.3,cz,4.96,.39,6.45,ice,.78)
frame(hx,14.51,cz,4.68,6.18,.73,.11,.14,steel)
plate(hx-1.98,14.57,cz,.29,.14,4.9,rust)
for j in range(12):
 z=cz-2.22+.396*j
 if j%2==0:plate(hx-1.98,14.65,z,.29,.042,.2,cream)
for r,y,m in [(1.38,14.57,steel),(1.24,14.69,dark),(1.09,14.8,grey),(.96,14.87,black),(.82,14.95,black),(.78,15.21,glass)]:
 rod((hx,y-(.032 if m==glass else .19),cz+.61),(hx,y,cz+.61),r,m,48)
for j in range(24):
 p=V((hx,14.71,cz+.61))+1.16*V((cos(j*pi/12),0,sin(j*pi/12)))
 rod(p,p+Y*.074,.056,silver,6)
label('08   /   EVA', (hx,14.54,cz-1.53),.566,blue);label('PRESSURE   LOCK', (hx,14.542,cz-2.08),.206,dark)
label('C08', (cx-3.0,14.018,cz+.64),.105,white)
for i in [-1,1]:
 for j in range(6):
  p=V((cx+i*3.49,13.96,cz-2.4+j*.96))
  plate(*p,.47,.33,.56,steel,.073)
  rod(p,p+Y*.28,.145,black,16);rod(p,p+Y*.31,.097,silver,6)
for z in [-28.1,-36.36]:
 for j in range(4):
  p=V((-16.6+j*2.1,13.13,z))
  plate(*p,1.76,.61,.47,dark,.059);plate(*(p+Y*.33),1.23,.15,.2,cool,.044)
light('廊下照明',(-13,14.8,-28.46),(0,-.52,-1),267,(.62,.82,1),5,.2)
B.save('C08 / 半开气闸 · 压力门和内舱',dock,.035)
# hinge runs, loom straps, pipes, heat exchangers
for sg in [-1,1]:
 x=-11+sg*8.08
 for j in range(6):
  z=-36.7+j*1.91
  plate(x,11.44,z,2.94,.95,1.78,C([steel,dark,blue]),.24)
  for i in range(7):plate(x,11.99,z+(i-3)*.209,2.64,.36,.083,C([grey,steel,silver]),.04)
 for j in range(4):
  x=-11+sg*(9.76+j*.35);d=10.29+j*.38
  path([(x*.94,6,-24),(x,d,-26),(x,d,-36),(x-.91*sg,d,-37),(x-1.08*sg,6,-40)],.141,C([silver,steel,rust,grey]))
  for z in [-27,-29.45,-32,-34.67]:rod((x,d,z),(x,d,z+.25),.19,dark)
for j in range(6):
 y=11.25+j*.284;z=-25.81-j*.32
 path([(-20,8,z-1),(-19,y,z),(-4,y,z),(-2,6,z-2)],.126,C([black,steel,dark,silver,gold]))
 for x in (-18,-17.6,-13,-8,-6):rod((x,y,z),(x+.17,y,z),.16,steel)
# catwalk and tether
for x in [-20,-17,-13,-9,-5]:
 beam((x,10,-40),(x,16,-36.11),.28,.46,steel,.065)
for j in range(27):
 x=-20.2+.588*j
 box((x,14,-36.04),(.55,4.41,.17),C([steel,dark,grey]),.05)
for y in [12.16,14.76,16.12]:box((-12.6,y,-36.29),(16,.23,.35),dark)
for a,e in [(-20.5,-15.8),(-12.63,-4.66)]:
 for z in [-35.34,-34.84]:rod((a,16.16,z),(e,16.16,z),.056,yellow)
 for j in range(5):
  x=a+(e-a)*j/4
  rod((x,16.16,-36.14),(x,16.16,-34.84),.055,steel);rod((x,16.16,-36.14),(x,16.16,-35.88),.105,dark)
for x,y,z,w in [(-18.63,14.44,-35.38,1.78),(-11.98,15.24,-35.56,1.03),(-17,14,-35.57,1.14)]:
 h=(-35.95-z)*-2
 box((x,y,z),(w,1.19,h),rust,.17);box((x,y,z+h*.38),(w+.039,1.21,.089),black,.1)
 for sg in [-1,1]:
  box((x+sg*w*.34,y,z),(.11,1.24,h+.034),steel)
 plate(x,y+.615,z,w*.43,.024,.23,white);label('O2', (x,y+.633,z),.17,dark)
for k in range(2):
 v=[]
 for i in range(83):
  a=i/82
  v.append(V((-18.6+6.76*a+sin(a*9)*.64,13.4+3.47*sin(a*pi)+k*.15,-31.4-3.61*sin(pi*a)-2.21*a+.14*sin(15*a)+.15*k)))
 path(v,.067 if k else .083,black if k else yellow)
 for i in [6,26,52,76]:rod(v[i],v[i+2],.102,steel)
for j in range(15):
 p=V((-18.81,12.43,-30.94))+Y*.05*j
 hoop(p,Y,.71+.03*sin(j),.045,rust,32)
rod((-18.81,11.4,-30.94),(-18.81,13.4,-30.94),.59,steel,32)
B.save('舱外 / 维修平台 · 脐带缆和气瓶箱',dock,.021)
