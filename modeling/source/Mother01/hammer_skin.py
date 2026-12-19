# cladding field, each inset follows the edge of its parent panel
def clip2(points,d,val,sgn):
 out=[]
 for a,c in zip(points,points[1:]+points[:1]):
  if (a[d]-val)*sgn>=0:out.append(a)
  if (a[d]-val)*(c[d]-val)<0:out.append(a.lerp(c,(val-a[d])/(c[d]-a[d])))
 return out
for i,(p,k) in enumerate(panels):
 x=273+i*.21
 if i==4:continue
 center=np.mean(p,axis=0);pts=[V(center+(np.array(t)-center)*.931) for t in p]
 for z in np.arange(-330.91,-65,26.31):
  t=clip2(clip2(pts,1,z,1),1,z+26.04,-1)
  for y in np.arange(U(175,198),570,29.7):
   f=clip2(clip2(t,0,y,1),0,y+29.43,-1)
   if len(f)<3 or abs(sum(a.x*c.y-c.x*a.y for a,c in zip(f,f[1:]+f[:1])))<80:continue
   poly(x-.57,x+U(.24,.67),[tuple(a) for a in f],C([k,k,k,clay,fog]))
   if len(f)==4 and abs(sum(a.x*c.y-c.x*a.y for a,c in zip(f,f[1:]+f[:1])))>1430:
    for v in [3,25]:pad(x+.04,y+v,z+4,1.44,.56,ash,.73,.12)
    if R.random()>.48:pad(x+.07,y+9,z+22,7.15,.65,slate,.62)
for a,c in [((247,-155),(278,-232)),((287,-249),(308,-291)),((319,-197),(304,-265)),((345,-293),(360,-222)),((377,-247),(430,-190)),((260,-81),(290,-85))]:
 splice(272,274.5,a,c,1.05,ash)
 for i in range(7):
  v=V(a).lerp(V(c),(i+.5)/7)
  disk(273,275,*v,.64,al,n=8)
for a,c in [((260,-129),(285,-133)),((312,-281),(344,-289)),((315,-276),(345,-284))]:
 splice(272,274.9,a,c,3.5,red)
for x,y,z,w,h in [(274,267,-97,29,11),(274,323,-248,10,23),(275,399,-204,17,12),(274,323,-106,22,12)]:
 shutter(x,y,z,w,h)
for x,y,z,w,h in [(274,281,-120,18,13),(274,286,-173,17,19),(274,319,-263,18,7),(274,324,-302,22,6),(275,383,-212,10,20),(275,421,-181,14,9)]:
 cell(x,y,z,w,h,h<9)
for j in range(3):
 splice(267,277,(220+6*j,-77),(243+6*j,-134),3,ash)
 splice(276,278,(221+6*j,-77),(233+6*j,-105),1.9,slate)
for i in range(12):
 a=V((276,241,-156)).lerp(V((276,298,-284)),i/12)
 c=a+V((0,3,-7))
 strut(a-V((7,0,0)),c,4,4,slate,.42)
# lower spine trailing edge & service flanges
for j in range(2):
 a=V((224+j*16,375,-286));c=V((224+j*16,497,-165))
 strut(a,c,19,18,iron,3)
 for k in range(9):
  p=a.lerp(c,k/9);u=a.lerp(c,(k+.9)/9)
  strut(p,u,22,20,C([ash,ash,slate]),2)
  strut(p,p.lerp(u,.3),23,21,al,2)
for i in range(12):
 a=V((251,375,-278)).lerp(V((251,481,-170)),i/12)
 strut(a-V((12,6,-5)),a+V((4,4,4)),11,10,C([ash,slate,fog]),1)
finish('检修舱口与板缝',.068)
# Nested rings with indexing keys, latches and banks of small lamps
for y,z,r,x in [(351,-165,38,276),(451,-111,24,326)]:
 for w,h,d,k in [(.91,.95,7,slate),(.696,.736,12,al),(.51,.556,15,ash),(.31,.384,18,slate)]:
  for j in range(8):
   a=tau*j/8
   arc(x+d-4,x+d+.18,y,z,w*r,h*r,a+.01,a+tau/8-.01,k,8)
 for j in range(24):
  a=tau*j/24
  u=y+r*.825*cos(a);v=z+r*.825*sin(a)
  disk(x+4,x+9.35,u,v,r*.033,iron,n=12);disk(x+9,x+9.62,u,v,r*.019,al,n=6)
  if j%3==0:
   arc(x+8,x+13,y,z,.65*r,.89*r,a-.055,a+.055,slate,4)
   arc(x+12,x+13.6,y,z,.73*r,.8*r,a-.042,a+.042,pearl,4)
 disk(x+17,x+19,y,z,r*.251,iron,n=16)
 disk(x+18,x+20,y,z,r*.19,ash,n=12)
 for j in (-1,1):pad(x+18,y,z+j*1.92,r*.28,.67,ice,2.37,.08)
 for j in range(3):
  t=pi*.65+j*.15
  arc(x+6,x+9.55,y,z,.81*r,.86*r,t,t+.091,red,4)
# suspension truss, lip
for j in range(4):
 pipe([(337,466,-103-j*3.7),(335,481,-103-j*3.7),(331,493,-109-j*3.7),(330,539-j*6,-131),(324,556,-131)],1.04,C([ash,al,slate]))
for j in range(8):
 y=477+j*12
 pad(319,y,-130,7,9,ash,11)
 pad(329,y,-130,3,8,al,1.29)
splice(320,335,(462,-131),(593,-142),4.5,slate)
splice(327,331,(478,-98),(568,-139),3.3,ash)
for j in range(5):
 y=600+j*23
 splice(318,326.6,(y,-130-j*2.3),(y+3,-145-j*2.3),.9,ash)
for j in range(6):
 y=502+j*16;z=-79-j*8.54
 splice(320,326.5,(y,z+6),(y-6,z-7),.61,ash)
 splice(318,326.62,(y+2,z+2),(y+8,z-1.25),.86,C([ash,red,fog]))
poly(323,326.8,[(648,-134),(672,-136),(679,-148),(655,-146)],red)
poly(323,326.8,[(677,-136.6),(683,-137),(691,-149),(684,-148)],red)
for j in range(7):
 pad(322,425+j*24,-144-j*.82,22,4,ash,2.45)
 pad(324,425+j*24,-144-j*.82,20,2.9,C([fog,slate,slate]),.72)
pad(255,414,-71,147,12,iron,59,2)
for j in range(6):
 cell(314,354+j*24,-71,21,9,j%2==0)
finish('气闸 · 环箍与线缆',.073)
# angular outboard return around the large flange
beam([(338,302,-170,17,9,3),(355,305,-171,26,24,6),(377,311,-182,24,26,6),(409,321,-210,21,22,4),(438,326,-225,14,12,3)],ash)
poly(290,314,[(352,-166),(365,-157),(409,-169),(428,-210),(409,-211),(376,-182)],clay,.07)
poly(306,321,[(373,-171),(414,-176),(439,-221),(419,-221)],fog,.09)
poly(316,323,[(388,-181),(405,-181),(427,-213),(416,-213)],ash,.07)
splice(317,325,(392,-186),(420,-208),4,iron)
for j in range(3):
 disk(318,325,406+j*9,-183-j*15,4.5,iron,n=24)
 disk(324,327,406+j*9,-183-j*15,3.24,slate,2.69,20)
splice(318,324,(409,-178),(416,-191),4.1,red)
strut((291,378,-187),(266,413,-214),8,9,ash,2)
strut((322,420,-218),(232,418,-225),13,12,slate,2)
for j in range(4):box(285+9*j,418,-222,4,14,15,ash,1)
finish('气闸侧支架',.29)
run('hammer_finish.py')
for j,y in enumerate([266,368,472,563,629]):
 x=np.interp(y,[w[0] for w in waist],[w[1] for w in waist])
 area(tag+' / 值守灯 %d'%j,(side*(x+20),y,-18),(side*(x+6),y+7,-44),12,3,750 if j!=2 else 1400,(.49,.74,1) if j!=2 else (1,.65,.36))
