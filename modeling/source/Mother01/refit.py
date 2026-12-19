# Lower the actual shell before rebuilding the trench.
co=np.empty(3*len(m.vertices),'f');m.vertices.foreach_get('co',co);co=co.reshape(-1,3)
X,Y,Z=co.T
weight=np.clip((46-np.abs(X))/16,0,1)*np.clip((119-Y)/34,0,1)*np.clip((Y+31)/40,0,1)*np.clip((Z-24)/25,0,1)
Z-=weight*23
m.vertices.foreach_set('co',co.ravel());m.update()
for sg in (-1,1):
 def wing(x):return sg*x
 # form continuous undercut shoulders and dark depth breaks
 beam([(y,wing(x),z,w,h,c) for y,x,z,w,h,c in [(-40,59,37,38,9,3),(-15,67,44,61,21,6),(36,70,51,66,24,7),(120,72,53,65,25,6),(178,75,50,67,21,5),(205,76,43,48,13,4)]],iron)
 beam([(y,wing(x),z,w,h,c) for y,x,z,w,h,c in [(-38,60,42,32,5,2),(-18,63,51,48,10,4),(24,64,59,52,13,5),(86,65,60,55,14,5),(152,70,61,59,14,5),(181,74,56,58,11,4)]],fog)
 for x,r,z,k in [(31,1.5,56,cu),(35,1,55,al),(103,2.3,47,ash),(110,1.2,45,al)]:
  xx=wing(x);pipe([(xx,-13,31),(xx,16,z),(xx,108,z),(xx,126,47)],r,k,18)
  for y in (18,22,48,81,101):
   line((xx,y,z),(xx,y+1,z),r*1.24,iron,18)
   box(xx,y,z-6,r*2.1,1.1,12,ash)
 for y0,y1,z,t,x,w,k in [(-28,8,47,59,63,43,ash),(9,37,59,63,63,46,fog),(38,83,64,65,64,51,pearl),(84,104,65,66,66,52,fog),(105,141,66,67,69,54,pearl),(142,175,67,59,73,51,fog)]:
  beam([(y0,wing(x-2),z,w-7,7,2),(y0+3,wing(x),z+.9,w,9,3.9),(y1-2,wing(x),t+.9,w,9,3.9),(y1,wing(x+1),t,w-5,7,2)],k)
 for y0,y1,z,x in [(39,82,69.9,65),(106,140,71.85,69)]:
  xx=wing(x)
  box(xx,y0+(y1-y0)/2,z,33,y1-y0-3,.9,iron,3.1)
  for i in range(3):
   yy=y0+3+(y1-y0-6)*(i+.5)/3
   box(xx,yy,z+.54,31,(y1-y0-6)/3-.5,.86,C([fog,ash,iron]),1.42)
   for u in range(6):
    k=ash if u%4!=2 else al
    box(xx,yy+u*1.13-3,z+1.13,26 if i else 21,.54,.64,k,.14)
   for dx in [-14.6,14.6]:bolt(xx+dx,yy,z+1,.24)
 for x in (43,88):
  yy=52 if x==43 else 64
  box(wing(x),yy,69.87,2.05,22,.86,red,.32)
  box(wing(x),yy-13,69.4,2.05,2,.6,pearl)
 # graded shorter side fins outside the bank
 for i in range(3):
  xx=wing(114+7*i);a=-23+7*i;t=123+i*12
  beam([(a,xx,37,5,4,1),(a+23,xx,48,6,15,2),(t-12,xx,49,6,17,1.5),(t,xx,44,5,10,2)],ash if i!=1 else fog)
 for y in [14,87,122]:
  strut((wing(86),y,58),(wing(155),y+29,32),11,10,ash,2)
  strut((wing(94),y,59),(wing(150),y+24,38),5,4,al,1)
 g.end('中段 / '+('右' if sg>0 else '左')+'肩 · 分层舱盖',.18)
# Plenum
for i in range(-2,3):
 x=i*10.8;z=50.2-1.3*abs(i)
 pipe([(x,-17,30),(x,11,z),(x,94,z),(x,134,73)],3.85 if i else 5.1,cu if i in [-1,1] else ash,32)
 for a in [12,27,30,54,79,92]:
  r=5 if i else 6
  line((x,a,z),(x,a+1.8,z),r,iron,32)
  line((x,a+.55,z),(x,a+1.1,z),r+.16,al,32)
 for dx in (-1.3,1.3):
  line((x+dx,10,z+(5.04 if i==0 else 3.66)),(x+dx,94,z+(5.04 if i==0 else 3.66)),.42,al if dx>0 else iron)
for y in [18,59,85]:
 box(0,y,40,87,4,13,iron,1)
 for i in (-1,1):box(i*33,y,50,5,4,24,ash,1)
for y,z,w in [(35,61,6.7),(88,63,4.2)]:
 box(0,y,z,90,w,2.3,iron,.57)
 for p in (-1,1):
  box(0,y+p*w*.45,z,90,.51,2,al)
  box(0,y+p*w*.45,z-.52,90,.62,.48,och)
  for x in [-29,-24,15,20,25]:box(x,y+p*w*.51,z-.3,2,.18,.31,warm)
 for i in range(15):
  box((i-7)*5.1,y,z+1.21,4.94,w-.3,.41,ash if i!=11 else fog,.11)
 for x in [-30,22]:strut((x,y,z-2),(x*1.39,y,z-15),2,2.4,ash,.28)
g.end('轴心 / 汇流廊与横向检修桥',.061)
for y,z,w in [(35,61,6.7),(88,63,4.2)]:
 for p in (-1,1):
  rails(V((-37,y+p*w*.44)),V((37,y+p*w*.44)),z+1.405,och if p>0 else al)
 area('检修桥底灯',(0,y-2,z-1.32),(0,y-15,45),35,.7,3800,(1,.48,.18))
g.end('轴心 / 不锈钢护栏',0)
for sg in (-1,1):
 # outer nacelles, three-piece shells and keel
 for face in [-1,1]:
  for j,(a,e,x,w,z) in enumerate([(-149,-113,186,40,30),(-112,-59,197,58,37),(-58,1,196,59,39),(3,54,195,58,38),(132,167,189,55,34)]):
   z*=face
   beam([(a,x*sg,z-face*4,w-9,5,1.7),(a+9,(x-2)*sg,z,w,8,3.5),(e-4,x*sg,z+face*.5,w-2,8,3.5),(e,x*sg,z,w-6,6,2)],ash if j%2==0 else fog)
   if j in (1,2,3):
    y=(a+e)*.5;ht=z+face*4.54
    box(x*sg,y,ht,w-14,e-a-15,1.33,iron,2)
    for r in range(3):
     xx=sg*(x-14+14*r)
     box(xx,y,ht+face*.93,13.4,e-a-16,1.67,C([fog,ash,ash,pearl]),1.3)
     if r==0 or j==1:
      for k in range(6):box(xx,y+k*2.22-7,ht+face*1.83,9,1.4,.49,iron,.35)
     else:box(xx,y+3,ht+face*1.86,2,17,.3,red if j==2 else fog)
    for xx in (-24,24):
     for yy in [-7,0,7]:line((sg*(x+xx),y+yy,ht-face*.71),(sg*(x+xx),y+yy,ht+face*.43),.62,al,10)
  for q in [174,211]:
   beam([(-151,q*sg,face*26,6,3,1),(-96,q*sg,face*34,9,8,2),(146,q*sg,face*34,8,9,2),(193,(q-15)*sg,face*26,5,4,1)],iron)
 # root of the flight deck and nacelle
 for y,h in [(178,53),(211,61),(245,61)]:
  strut((sg*186,y-18,18),(sg*128,y+39,h),13,14,ash,3)
  strut((sg*186,y-18,24),(sg*128,y+39,h+5),6,6,fog,2)
  strut((sg*193,y-13,21),(sg*149,y+57,-29),6,9,iron,2)
 for y in [33,122,176,263,328,460,532]:
  x=sg*(77 if y<300 else 61);z=-51 if y<300 else -58
  beam([(y,x,z+2,41,7,2),(y+10,x,z,47,12,4),(y+41,x,z,46,11,3),(y+48,x,z+1,33,7,3)],fog if y in (122,460) else ash)
  box(x,y+20,z-5.94,26,23,1.6,iron,2.1)
  for h in range(7):box(x,y+11+3*h,z-6.85,23,1.48,.75,ash,.32)
 g.end('分离舱 / '+('右舷' if sg>0 else '左舷')+' · 外壳与底龙骨',.15)
# first pass service station
for yy in [-110,-82,-54,-26,30,58,114]:
 for zz in [-10,9]:
  box(225,yy,zz,3.5,2.8,13,ash,.67)
  box(226.8,yy,zz,.8,2.1,10.8,fog,.25)
  for v in [-3,3]:line((227,yy,zz+v),(227.35,yy,zz+v),.279,iron,8)
 for p in (-1,1):
  strut((224,yy,p*6),(224,yy+7,p*15),1.43,1.71,iron,.31)
  strut((225,yy,p*6),(225,yy+7,p*15),.72,.85,al,.2)
box(225,-66,-7,13,16,.7,ash,1)
box(221,-66,-6.53,7,13,.4,iron,.51)
for y in [-72,-60]:strut((218,y,-14),(230,y,-7.33),.67,1,al,.18)
rails(V((231,-73)),V((231,-59)),-6.65,och)
box(221,-67,-5.21,3.4,6,2.64,fog,.19)
box(222.73,-67,-5.09,.15,5.51,2.3,rub)
box(222.91,-65,-5.11,.28,1.74,2.38,och)
box(222.94,-68,-4.05,.24,2.8,.11,warm)
area('舱门漏光',(223.2,-68,-4.13),(226,-67,-7),2.7,.4,173,(1,.55,.23))
g.end('右舷 / 半开气闸与登乘台',.042)
