ships=hull
prow=b.data.collections['07  /  垂艏 · 折角侧板']
def reshape(P):
 x,y,z=P.T.copy()
 f=np.clip((-z-28)/304,0,1);h=np.clip((956-y)/309,0,1)
 P[:,2]=z+59*f**1.28
 P[:,1]=y-50*(1-f)*h+12*f*h
 P[:,0]=x*(1.15-.39*f)
 return P
for ob in list(prow.objects):
 if '圆形检修舱' in ob.name:
  for i,k in enumerate(ob.data.materials):
   if k==M[red]:ob.data.materials[i]=M[slate]
 update(ob,reshape(xyz(ob)))
# Sweep the shoulder into the body. Work in successive diagonal facets, over a deep maintenance opening.
for sn in both():
 beam([(485,119,-75,97,36,10),(571,137,-80,118,76,18),(655,131,-84,105,87,16),(797,117,-70,109,76,19),(936,100,-44,107,55,14),(1030,83,-21,88,31,8)],ash)
 poly(79,157,[(482,-50),(899,-21),(945,-57),(741,-99),(642,-126),(527,-111)],iron,.069)
 poly(77,141,[(564,-80),(737,-80),(670,-146),(637,-150),(601,-133)],slate,.084)
 poly(64,103,[(578,-113),(642,-104),(711,-190),(704,-225),(670,-213)],fog,.044)
 poly(75,121,[(559,-86),(672,-98),(637,-138),(617,-145)],clay,.034)
 finish('前龙骨 · 斜向根肋',.57)
 def run_plate(a,c,w,k):
  splice(111,155,a,c,w,k)
 for a,c,w,k in [((554,-102),(630,-114),18,fog),((633,-114),(711,-94),16,clay),((713,-94),(798,-78),11,slate),((801,-78),(927,-54),9,fog)]:
  run_plate(a,c,w,k)
 for j in range(9):
  y=613+j*27;z=-100+max(y-635,0)*.197
  pad(98,y,z,24,14,iron,54,2.1)
  if j in [1,2,6]:shutter(152,y,z,23,11)
  else:cell(152,y,z,22,10,j in [0,5])
 for j in range(3):
  pipe([(141,545,-86+j*2.3),(158,635,-100+j*2.3),(156,701,-86+j*2.3),(137,876,-49+j*2.3)],.86,[ash,al,slate][j])
 for j in range(12):
  y=575+j*16
  pad(102,y,-92+max(y-633,0)*.166,1.95,13,slate,57)
 finish('前龙骨 · 通风腰线',.083)
 # chamfered aft return over exposed inner struts
 for j in [1,-1]:
  for i in range(2):
   a=V((237+j*45,201+i*13,88 if j>0 else -94));d=V((282+j*56,273,54 if j>0 else -62))
   strut(a,d,10,11,ash,1.8)
 for j in range(8):
  y=317+35*j
  if j==1:box(184,y,-24,9,6,22,iron,.48)
  for Z in [-17,-33]:
   pad(184,y,Z,25,10,ash,29)
   if (j+sn)%3:cell(213,y,Z,23,7,j%2==0)
   else:shutter(213,y,Z,22,8)
 finish('弧翼 · 夹层隔框',.117)
# secondary coatings retain underlying chips
for idx in set([26,29,32,65,66,67,74,75,76,pearl,red,och]):weather(M[idx],.137 if idx!=26 else .73,.012,.69)
for name,f in [('Sun.001',.67),('Sun.002',.51),('Sun.003',.4),('Sun.004',.56),('护卫舰 · 行星反照',.68),('地球反照 · 舷侧',.7)]:
 s.objects[name].data.energy*=f
s.objects['Sun'].data.angle=.011
ships=work
include('station.py')
