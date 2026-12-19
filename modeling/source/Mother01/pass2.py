assert all(x.name in ('Sphere','低层云底','中层云脊','高层云顶','高层大气') for x in sky.objects if x.type=='MESH')
# soften the directional return, retain the warm grazing sun
for x in sky.objects:
 if x.name.startswith('HM') or '护卫' in x.name:x.data.energy*=.49
 if x.name=='Sun.003':x.data.energy*=1.52
s.view_settings.exposure=-.165
for x in light.objects:
 if x.name.startswith('Service'):x.data.energy*=.53
 if x.name.startswith('Apron'):x.data.energy*=.67
# slanted fairleads at both penetrations
for i in range(-2,3):
 x=i*10.8;z=50.2-1.3*abs(i)
 for pos,dir0 in [(V((x,3,z-(z-30)*8/28)),V((0,28,z-30)).normalized()),(V((x,111,z+(73-z)*17/40)),V((0,-40,z-73)).normalized())]:
  r=4.89 if i else 6
  for a,e,rad,k in [(-6,3,r,iron),(2.7,3.6,r+.41,al),(3.6,6.5,r-.16,ash),(6.45,7,r,cu)]:
   line(pos+a*dir0,pos+e*dir0,rad,k,32)
  for u in range(8):
   d=V((cos(pi*u/4),0,0))*r*.912+V((0,dir0.z,-dir0.y))*sin(pi*u/4)*r*.912
   line(pos+3.2*dir0+d,pos+4*dir0+d,.22,al,6)
box(0,-9,44.2,62,18,14,iron,3)
box(0,-10,51.3,60,15.8,1.25,fog,1.9)
box(0,-9,52.1,36,9,.81,ash,.9)
for q in (-1,1):
 box(24*q,-9,52.08,8.8,12,.65,ash,1.1)
 for v in range(6):box(24*q,-14+v*1.92,52.41,7,1.06,.17,iron)
 for x in [17,27]:
  for yy in [-16,-3]:bolt(x*q,yy,52,.21)
 for z in (44,47,49):
  box(q*21,-18.1,z,12,.37,.66,ash)
 box(q*24,-18.26,46,4,.34,.31,warm)
 # stepped fascia, visible milled perimeter lips
 for i,(a,e,z,h,x,w) in enumerate([(-23,6,53,63,62,35),(12,34,65,68,63,34),(86,102,71,71,66,35),(145,172,72,64,73,33)]):
  beam([(a,q*x,z,w-4,1.42,.47),(a+2,q*x,z+.9,w,2.1,.83),(e,q*x,h,w,1.65,.48)],iron)
  for dx,wd in [(-9,13),(7,17)]:
   k=ash if i==1 else fog
   beam([(a+2,q*(x+dx),z+1.87,wd-2,1,.31),(e-1,q*(x+dx),h+.91,wd,1.3,.41)],k)
   for off in [-4,4]:
    strut((q*(x+dx+off),a+4,z+2.45),(q*(x+dx+off),e-4,h+1.72),.51,.33,al)
 for y,z in [(39,69.8),(81,70.3),(109,71.55),(138,72.1)]:
  for x in [45,86]:
   box(q*x,y,z,3.8,2.2,1.3,ash,.52)
   bolt(q*x,y,z+.68,.38)
 for x,z in [(41,68.65),(87,68.6)]:
  for y in [41,48,71,78,115,123,132]:
   box(q*x,y,z+(2 if y>100 else 0),2.6,5,2.45,ash,.31)
   line((q*x,y-2,z+1.22+(2 if y>100 else 0)),(q*x,y+2,z+1.22+(2 if y>100 else 0)),.44,al,14)
 for y,z in [(23,55),(54,56),(73,56)]:
  box(q*38,y,z,1.9,10,6,iron,.3)
  box(q*37,y,z,1.3,7,.51,ice)
  area('侧壁冷光',(q*36,y,z),(q*16,y,41),6,1,1200,(.56,.73,1))
g.end('管井 / 护套、检修面和定位件',.064)
for q in (-1,1):
 for y in [207,242,356,413,503,563]:
  for i in range(24):
   x=(q*132+U(-29,29));dy=U(2,15)
   if abs(abs(x)-132)<2:continue
   z=72.608 if y>267 else 72.33
   strut((x,y,z),(x+U(-.32,.32),y+dy,z),U(.07,.46),.027,C([ash,iron,25]))
 for j in range(78):
  x=q*U(92,154);y=C([218,253,480,526])+U(-3,4)
  box(x,y,72.63,U(.1,.6),U(.4,7),.047,C([ash,25,26]))
g.end('甲板 / 轮迹与修补',0)
# service gallery
for y in [-137,-110,-82,-54,-26,2,30,58,114]:
 for sign in [-1,1]:
  z=sign*9
  box(227.45,y,z,.66,1.88,11.7,iron,.23)
  box(227.87,y,z,.36,1.49,10.9,ash,.13)
  for j in [-4.8,-3.7,2.7,4.8]:
   box(228.07,y,z+j,.33,2.24,.45,al,.12)
   for dy in [-.75,.75]:line((228.11,y+dy,z+j),(228.35,y+dy,z+j),.14,rub,8)
  box(228.15,y,z,.22,1.16,4.41,fog,.12)
  for u in range(9):box(228.28,y,z+u*.41-1.8,.14,.91,.18,rub)
  for dy in (-1.3,1.3):
   pipe([(226,y+dy,z-6),(227.47,y+dy,z-5.3),(227.47,y+dy,z+5.2),(226,y+dy,z+6)],.18,cu if dy>0 else ash)
  box(227.89,y,z-3.13,.31,1.28,.46,och)
  for u in range(5):box(228.08,y-.47+u*.23,z-3.13,.12,.076,.32,iron)
  for dz in [-5,5]:
   box(226,y,z+dz,4.1,3,.86,ash,.26)
   box(227.8,y,z+dz,.77,2.7,.33,iron,.13)
 # fasteners
 for dy in (1,6,18,24):
  box(228.37,y+dy,.52,1.69,1.34,1.74,iron,.32)
  box(229.21,y+dy,.52,.32,1.08,1.43,ash,.12)
  for zz in [.14,.93]:line((229.24,y+dy,zz),(229.48,y+dy,zz),.209,al,6)
 for h in [12.4,13.1,14.6]:
  line((222,y,h),(222,y+28,h),.21,al if h==13.1 else cu)
  for yy in [y+4,y+13,y+23]:line((222,yy,h),(222,yy+.38,h),.31,iron)
 for j in range(4):
  x=225+U(-1,1);yy=y+U(4,25)
  line((x,yy,13.1),(x,yy,16.7),.165,ash)
for y in (-100,-95,-72,-65,-60,-53):
 box(228.75,y,-.68,1.6,2,.42,iron,.23)
 box(229.56,y,-.67,.15,1.74,.22,fog,.06)
# service trolley fittings, nested ports, worklight guards
for yy in [-87.4,-84.4]:
 for z in [3.53,5.45]:
  line((227.7,yy,z),(228.17,yy,z),.16,al,8)
for y in [-89,-83]:
 box(227.9,y,4.21,.41,.29,3.05,ash,.08)
for y in [-89,-81]:
 box(227.72,y,1.29,2.39,.53,.78,iron,.12)
for z in [2.87,5.23]:
 box(228,-85.92,z,.28,5.7,.11,al,.045)
for y in [-90,-89.5,-89.1]:
 pipe([(225,y,4.61),(227.3,y-1.37,4.21),(227,y-2,2.18),(224,y-7,1.81),(222,y-8,2.68)],.093 if y!=-90 else .14,iron if y!=-90 else och)
for z in [-10.6,-10.1,-9.6]:
 line((215,-110,z),(215,-55,z),.202,ash if z<-10 else cu)
for yy in [-106,-98,-83,-75,-61]:
 box(215,yy,-10,1.21,.48,2.61,iron,.13)
g.end('泊位 / 导轨止挡、束线及工装',.034)
