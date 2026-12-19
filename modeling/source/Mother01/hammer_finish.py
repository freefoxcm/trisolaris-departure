# Retain the measured underside taper of the forward shelf
def under(r0,r1,count,top=False):
 y0,x0,z0,w0=r0;y1,x1,z1,w1=r1
 def P(t,u):
  return V((x0+w0*t,y0,z0)).lerp(V((x1+w1*t,y1,z1)),u)
 def strip(t,T,u,U,k,X):
  d=[P(t,u),P(T,u),P(T,U),P(t,U)]
  if not top:d.reverse()
  patch(*d,-1.75,X,k,.045)
 for j in range(count):
  for i,(t,T) in enumerate([(-.46,-.18),(-.167,.17),(.18,.46)]):
   a=(j+.02)/count;c=(j+.98)/count
   strip(t,T,a,c,C([slate,ash,slate,iron] if i==1 else [fog,clay,slate]),1.09)
   if i==1:
    strip(t+.03,T-.03,a+.12/count,c-.12/count,iron,1.52)
    for h in range(5):
     u=a+(.185+h*.126)/count
     strip(t+.048,T-.048,u,u+.051/count,slate,2.02)
   else:
    for h in (t+.03,T-.09):
     strip(h,h+.047,a+.085/count,a+.16/count,iron,1.42)
under((441,264,-162,76),(504,263,-160.5,81),3)
under((504,263,-160.5,81),(607,251,-167.5,83),4)
under((607,251,-167.5,83),(755,234,-169,48),6)
under((414,147,-297,68),(522,137,-307,57),5)
under((522,137,-307,57),(571,135,-305.5,47),2)
under((525,246,-52,79),(605,241,-77,77),4,True)
under((605,241,-77,77),(708,227,-109,59),5,True)
under((708,227,-109,59),(747,226,-125,46),2,True)
# Longitudinal strings and relief on underside between the pylons
for j in range(3):
 a=V((103+4*j,281,-73));c=V((107+4*j,517,-71))
 strut(a,c,4.2,8,iron,1)
 for t in range(12):
  p=a.lerp(c,t/12);q=a.lerp(c,(t+.92)/12)
  strut(p,q,4.5,9.4,C([ash,slate,al]),.88)
for j in range(6):
 a=V((110,290+j*36,-53));c=V((134,310+j*30,-139))
 strut(a,c,9,11,slate,2);strut(a.lerp(c,.37),a.lerp(c,.52),13,15,ash,2)
for j in range(4):
 a=V((145+j*9,366,-256));c=V((145+j*9,555,-96))
 strut(a,c,8,11,iron,1)
 for i in range(12):
  v=a.lerp(c,i/12);u=a.lerp(c,(i+.94)/12)
  strut(v,u,9,14,C([slate,ash,slate,fog]),1.5)
  if i%3==1:strut(v,v.lerp(u,.34),10,16,al,1)
finish('腹面 · 检修板与纵梁',.085)
# stair-stepped service balconies under the shoulder, segmented edge
for y0,y1,x0,x1,z0,z1 in [(244,343,305,343,2,8),(343,522,343,343.5,8,7),(522,632,343.5,317,7,3),(632,712,317,276,3,1)]:
 a=V((x0,y0,z0));c=V((x1,y1,z1));n=round((y1-y0)/18)
 for j in range(n):
  p=a.lerp(c,j/n);q=a.lerp(c,(j+.956)/n)
  strut(p-V((3,0,0)),q-V((3,0,0)),8,5.6,iron,.5)
  strut(p,q,3.4,3.9,C([slate,slate,ash]),.41)
  strut(p.lerp(q,.06)+V((0,0,1)),p.lerp(q,.35)+V((0,0,1)),4.17,.81,C([ice,al,al,fog]),.18)
  if j%4==2:
   strut(p.lerp(q,.44),p.lerp(q,.67),4,6,ash,.7)
# downward shell panels and stepped work bays at the joint
poly(249,288,[(234,-67),(249,-62),(367,-62),(355,-95),(277,-93),(269,-83),(242,-81)],ash,.12)
for j in range(5):
 y=259+21*j
 if j in [0,3]:
  shutter(288,y,-73,17,11)
 else:cell(288,y,-73,18,10,True)
for j in range(2):
 pipe([(279,252,-73+j*2),(291,266,-82+j*2),(291,326,-83+j*2),(291,340,-92+j*2),(273,346,-94+j*2)],.72,C([slate,al]))
for i in range(9):
 pad(277,268+i*8,-82,1,6,ash,15.3)
# access ladder and recessed access modules near aft edge
for y,z,w,h in [(265,-161,10,13),(284,-193,7,8),(282,-206,6,9),(339,-222,12,8),(322,-119,9,7),(372,-240,8,7),(310,-275,6,5)]:
 cell(274,y,z,w,h)
for u,v in [((278,300,-282),(278,270,-215)),((278,320,-193),(278,306,-252)),((278,360,-218),(278,351,-263))]:
 a,c=V(u),V(v)
 for j in range(2):
  delta=V((0,j*2.6,0));line(a+delta,c+delta,.37,slate,8)
 for t in np.arange(0,1,.044):
  p=a.lerp(c,t)
  line(p,p+V((0,2.6,0)),.17,al,8)
 for t in [0,.26,.51,.76,.99]:
  p=a.lerp(c,t)
  box(p.x-6,p.y+1.3,p.z,13.25,4.2,1,ash)
for j in range(9):
 t=1.77+j*.18
 arc(313,326.46,451,-113,39,44,t,t+.15,C([clay,slate,fog]),5)
 arc(324,326.59,451,-113,40,41,t+.03,t+.13,ash,4)
finish('舷灯 · 爬梯与观察窗',.053)
