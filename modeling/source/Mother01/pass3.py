run('seal.py')
for k in (pearl,ash,fog,al,iron,cu):
 for n in M[k].node_tree.nodes:
  if n.type=='TEX_NOISE':n.inputs['Scale'].default_value*=2.5
  if n.type=='BUMP':n.inputs['Distance'].default_value=.0018
  if n.type=='VALTORGB':
   for el in n.color_ramp.elements:el.position=.5+1.64*(el.position-.5)
# Pick up the fasteners and segmented bands from oblique angles
for i in range(-2,3):
 x=i*10.8;z=50.2-1.3*abs(i)
 for y in [13,31,56,80]:
  box(x,y,40,8,3,12,iron,.94)
  for u in [-1,1]:
   box(x+4.4*u,y,z-2,1.3,2,5,ash,.21)
   bolt(x+4.4*u,y,z+.51,.27)
  for u in range(9):
   rad=6.13 if not i else 5.15
   h=pi*u/8
   line((x+cos(h)*rad,y-1.8,z+sin(h)*rad),(x+cos(h)*rad,y+.91,z+sin(h)*rad),.18,al,6)
# Locally replate the recessed penstocks using varying sections
for sg in (-1,1):
 for j,(a,e,z,t,x,w) in enumerate([(-26,8,53,65,62,35),(11,34,65,69,63,35),(85,102,72,73,66,34),(143,173,73,65,73,34)]):
  def panel(px,py,wd,ln,ht,depth,k):
   def row(y,di,dz):return (y,sg*px,z+(t-z)*(y-a)/(e-a)+ht+dz,wd-di,depth,.09)
   g0=min(wd*.15,ln*.15,.77)
   beam([row(py-ln/2,g0,0),row(py-ln/2+g0,0,.03),row(py+ln/2-g0,0,.03),row(py+ln/2,g0,0)],k)
  y=(a+e)/2;length=e-a
  panel(x,y,w+1,length-1,2.15,2.7,iron)
  dx=U(-4,5)
  for zz in [-1,1]:
   wid=w/2-zz*dx-.39;cx=x+dx+zz*(wid/2+.18)
   panel(cx,y,wid,length-1.86,3.44,.83,C([fog,ash,fog,pearl]))
   if (sg+j*2+zz)%4==0:
    for u in range(7):panel(cx,y-4+u*1.29,wid-3.8,.62,3.95,.27,iron)
   else:
    panel(cx,y+1,wid*.69,length*.49,3.96,.35,iron)
    panel(cx,y+1,wid*.69-.48,length*.49-.55,4.1,.32,ash if zz<0 else fog)
    for dy in range(3):panel(cx,y+dy*.85-2,wid*.42,.27,4.37,.28,al)
   for u in range(9):
    panel(cx+zz*(wid/2-.72),U(a+1.8,e-1.8),.28,U(.11,1.26),3.89,.16,C([al,iron,ash]))
  panel(x+1,y-length*.36,4,.92,4.05,.33,red if j%2==0 else och)
 for y,z in [(25,58),(55,58),(82,58)]:
  strut((sg*34,y,z-13),(sg*38,y,z+4),1.74,2.27,iron,.38)
  box(sg*35,y,z-1,5,3.2,2.05,ash,.49)
  bolt(sg*35,y,z,.26)
 # side inspection band
 for yy in [-3,17,41,77,116]:
  for x in [99,102]:
   line((sg*x,yy,48),(sg*x,yy,58),.51,ash)
   line((sg*x,yy,56),(sg*x,yy,58.51),.33,al)
g.end('精修 / 管井锚座与独立分片',.036)
# side station: lamp cages, open rails, worn curbs. Actual portal at y=-65
for y in [-73.5,-58.5]:
 for j in range(2):
  x=229+j*.63
  line((x,y,-11),(x,y,-3.35),.26,ash if j else cu)
for y in [-71,-59]:
 box(231,y,-9.61,1.8,2.1,6.1,ash,.45)
 for z0 in [-12,-10,-8]:
  box(232,y,z0,.52,1.82,.42,fog,.11)
for y in [-70,-61]:
 area('琥珀边灯',(234,y,-4),(230,y,-10),1.34,.83,310,(1,.184,.036))
for y in [-114,-93,-72,-56]:
 area('内舱反射',(194,y,-2),(202,y,-13),6,2,2580,(.56,.71,1) if y!=-93 else (1,.54,.3))
 box(194,y,-1.8,3.6,6.4,.71,ash,.27)
 box(194,y,-2.23,2.7,5.2,.27,ice,.23)
for yy in [-116,-92,-76,-61]:
 for x in [204,212]:
  box(x,yy,-13,3.2,3.7,3.88,ash,.25)
  box(x+1.63,yy,-13,.17,3.22,3.12,iron,.07)
  for dh in [-1,1]:
   box(x+1.77,yy+dh*1.31,-13,.25,.25,3.44,och,.08)
  box(x+1.81,yy,-12.4,.22,1.4,.38,fog)
for y in [-81,-109,-54]:
 for z in [-8.8,8.8]:
  box(228.59,y-1,z,.54,1.9,6,iron,.12)
  for q in range(8):box(228.95,y-1,z-2.4+q*.65,.35,1.72,.18,ash,.07)
for yy in [-112,-89,-70]:
 for j in range(60):
  y=U(yy-9,yy+8);z=C([-.31,1.02,1.22,1.33])
  box(229,y,z,.08,U(.14,.67),U(.034,.089),C([iron,ash,al]))
g.end('精修 / 舱内补给架与临时照明',.031)
# pad borders, service hatches and tread scuffs at actual shuttle pads
for x,y in [(222,344),(226,409),(224,481),(-221,327),(-238,447),(-239,510)]:
 for sg in [-1,1]:
  cx=x+sg*14
  box(cx,y,72.17,1.02,24,.36,25,.17)
  for dy in [-10,0,10]:
   box(cx,y+dy,72.46,1.92,2.1,.47,iron,.35)
   bolt(cx,y+dy,72.76,.34)
 for j in range(80):
  xx=x+U(-13,13);yy=y+U(-15,15)
  strut((xx,yy,72.31),(xx+U(-.22,.46),yy+U(.3,3.1),72.31),U(.04,.41),.04,C([ash,25,fog]))
for x,y in [(238,355),(205,438),(-212,368),(-244,482),(184,572)]:
 box(x,y,72.31,7.2,13,.48,iron,.65)
 for k in [0,1]:
  box(x,y+3.1-6.2*k,72.59,6.77,5.93,.41,C([ash,fog,pearl]),.54)
  box(x+2,y+3.1-6.2*k,72.87,.48,2.5,.21,och)
for x,y in [(245,382),(-205,518),(-201,320)]:
 box(x,y,73.4,4.3,8,2.8,ash,.75)
 box(x,y-1.49,75.2,3.81,3.86,1.62,och,.31)
 for side in [-1,1]:
  for yy in [-2.4,2.4]:line((x+side*1.82,y+yy,72.98),(x+side*2.43,y+yy,72.98),.97,rub,18)
  box(x+side*1.9,y-1.63,75.27,.1,2.93,.85,iron)
 box(x,y+3.6,74.85,2.4,.43,.36,warm)
for y in [376.6,487.5]:
 box(23,y,73,3.2,14,2.1,fog,.38)
 rails(V((24.5,y-7)),V((24.5,y+7)),74,och)
g.end('精修 / 系留点、检修车与踏步',.026)
