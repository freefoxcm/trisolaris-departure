def polar(a,r,z):return V((cos(rad(a))*r,sin(rad(a))*r,z))
def band(a,d,section,m,n=4):
 B.loft([[polar(a+(d-a)*j/n,r,z) for r,z in reversed(section)] for j in range(n+1)],m)
def tile(a,d,r,u,z,q,h,m,n=4):
 band(a,d,[(r,z-h),(u,q-h),(u,q),(r,z)],m,n)
start=119;end=452
band(start,end,[(83,-5.4),(101,.64),(101.5,3.21),(84,.36)],dark,320)
for i in range(54):
 a=start+i*(end-start)/54;d=a+(end-start)/54
 m=C(skins)
 tile(a+.032,d-.032,82,86,.46,1.26,2.55,m,7)
 tile(a+.032,d-.032,98.4,102,3.38,4.18,3.27,C(skins),7)
 tile(a+.033,d-.033,82,101.8,-4.29,1.74,1.52,m,7)
 tile(a+.019,d-.019,84.3,86.7,-3.99,-3.2,1.99,blue,7)
 tile(a+.055,d-.055,86.1,98.3,1.24,3.46,.9,steel,7)
 if i%9 in (0,8):
  for j in range(3):
   r=86.1+j*4
   tile(a+.09,d-.09,r,r+3.88,1.4+j*.72,2.1+j*.72,1,C(skins),6)
  tile(a+.19,a+.61,83,101,1,4.45,1.08,blue if i%9 else dark)
  tile(d-.85,d-.63,86,99,1.52,3.94,.48,rust if i%9 else grey)
 else:
  for j in range(4):
   r=86.2+j*3.02;z=1.46+j*.54
   for k in range(5):
    l=a+.09+k*1.198
    tile(l,l+1.14,r,r+2.91,z,z+.52,.33,pv if U(0,1)<.93 else blue,2)
    for u in (1,2):tile(l,l+1.14,r+u*.96,r+u*.96+.024,z+u*.173+.02,z+u*.173+.024,.05,steel,1)
 for k in range(9):
  l=a+.08+k*.666
  tile(l,l+.23,101.55,102.1,1.25,1.45,.96,C([grey,dark,steel]),1)
  if k==0 or k==8:
   tile(l,l+.32,81.65,82.93,-1.76,-1.28,3.92,steel,1)
 if i%3==0:
  tile(a+.2,a+1.1,99,101,3.95,4.46,.75,steel)
  p=polar(a+.62,100,4.1);rod(p,p+Z*.9,.26,green if i<28 else red)
 for j in range(3):
  l=a+.09+j*2;tile(l,l+1.93,92,97,-1.07,.44,1.97,C([grey,ice,steel]),3)
for r,z,q,m in [(82.25,-2.9,.47,steel),(82.23,-4.52,.28,gold),(101.99,3.28,.12,silver),(102,2.1,.15,dark),(101.8,.46,.2,steel)]:
 path([polar(start+(end-start)*i/400,r,z) for i in range(401)],q,m)
for a,sg in [(start,-1),(end,1)]:
 k=polar(a+90*sg,1,0);u=polar(a,1,0)
 for j in range(9):
  p=polar(a,83.55+2*j,-2.33+j*.575)
  for v,r,m in [(0,.93,steel),(.23,.78,black),(.48,.51,gold),(.54,.34,pv)]:rod(p+k*(v-.18),p+k*v,r,m,16)
  for h in [-1,1]:rod(p+Z*h*1.58,p+Z*h*1.58+k*.54,.17,cool if j%4==0 else silver)
B.save('C 环 / 54 区相控阵及馈线',ring,.026)
def dish(p,k,r,name):
 a,d,h=basis(k);p=V(p);n=72
 def at(t,w,z=0):return p+r*((cos(w)*a+sin(w)*d)*t+h*(.31*t*t+z))
 rod(p-r*.36*h,p+.08*r*h,r*.195,dark,28);rod(p-.26*r*h,p-.21*r*h,r*.32,steel,36)
 for i in range(24):
  w=i*tau/24
  for j in range(7):
   u=.105+j*.127;v=u+.126
   B.loft([[at(u,q,0),at(v,q,0),at(v,q,-.016),at(u,q,-.016)] for q in [w+.002+t*(tau/24-.004)/3 for t in range(4)]],C([cream,ice,grey,ice]) if j<6 else C([steel,silver]))
  path([at(.12+.11*j,w,-.025) for j in range(9)],.013*r,steel)
  if i%6==0:
   rod(at(.86,w),p+h*.66*r,.015*r,dark)
   rod(at(.86,w),at(.86,w,.041),.038*r,gold)
 for u in [.26,.6,.99]:hoop(p+h*r*(.31*u*u-.029),h,u*r,r*.018,steel,72)
 for z,l,t,m in [(.55,.16,.061,dark),(.57,.078,.105,gold),(.71,.077,.043,silver),(.018,.08,.144,steel),(.1,.036,.075,black)]:
  rod(p+z*r*h,p+(z+l)*r*h,r*t,m,24)
 B.save(name,ring)
dish((2,14,-30),(.37,1,.31),6.4,'近场 / 主抛物面与馈源')
beam((-4,6,-33),(2,13,-30),2.7,2.9,steel,.6)
dish((-23,-10,16),(-.93,-.7,.16),5.3,'背向 / 星间中继')
beam((-19,-4,13),(-23,-10,16),2.4,2,grey,.42)
dish((39,-12,-12),(.52,-1,.39),3.6,'副桅 / 时标')
beam((38,-9,-12),(39,-12,-12),1.7,1.4,steel,.3)
dish((-4,2,-239),(-.62,.74,-.28),2.7,'腹鳍 / 遥测')
beam((-4,0,-238),(-4,2,-239),1.16,1.4,steel)
# Subsurface shoulders, lateral arrays, circumferential radiator packs
for z,r in [(-48,11),(-54,12),(14,13),(-77,11)]:
 x=sample(z,main)[0]
 for sg in [-1,1]:
  p=V((x+sg*r*.71,0,z))
  for j in range(6):
   u=p+X*sg*(j*.64);rod(u,u+X*sg*.58,4.21-j*.38,C([steel,grey,dark]),20)
  rod(u,u+X*sg*.64,1.43,black,20);rod(u,u+X*sg*.73,.98,pv,20)
for sg in [1,-1]:
 for i in range(5):
  z=20.4+5.13*i;x,w,d=sample(z,main);p=V((x,d*sg,z))
  box(p,(10,.84,4.72),steel,.32);box(p+Y*sg*.42,(9.56,.32,4.25),dark,.14)
  for j in range(14):
   box(p+Y*sg*.71+X*(j-6.5)*.66,(.3,.43,4),C([blue,steel,silver]),.06)
 for z in [-66,8,50,94]:
  x,w,d=sample(z,main);p=V((x,sg*d,z))
  box(p,(w*1.52,2.1,3.55),dark,.78)
  for j in range(int(w*1.4)):
   a=p+X*(j-int(w*1.4)/2+.5)+sg*1.08*Y
   box(a,(.82,.23,1.1),C([pv,pv,black,warm,cool]),.064)
  box(p+1.64*Z,(w*1.57,3,.43),ice,.35)
B.save('调向轴承 / 热控百叶与观察层',hull,.058)
def label(txt,p,size,m,k=Y,depth=.009):
 f=b.data.curves.new(txt,'FONT');f.body=txt;f.size=size;f.align_x='CENTER';f.align_y='CENTER';f.extrude=depth;f.materials.append(m)
 o=obj('铭牌  /  '+txt,f,dock);o.location=p;o.rotation_euler=V(k).to_track_quat('Z','Y').to_euler()
for sg in (-1,1):
 box((-7,sg*7.66,71),(14,1.07,14.19),blue,.43)
 label('08',(-7,sg*8.22,72),9.2,white,sg*Y)
 label('R E L A Y',(-7,sg*8.24,67.18),1.54,ice,sg*Y)
B.save('呼号 / 舰籍',hull,.054)
