sun.rotation_euler=V((.91,-.225,-.685)).to_track_quat('-Z','Y').to_euler();sun.data.energy=7.9;sun.data.angle=.021
s.objects['Sun.002'].data.energy=1.31
# retune the hot throat
for i,(x,y,z,r) in enumerate([(50,-287,0,21),(-50,-287,0,21),(15,-286,-10,11.7),(-15,-286,-10,11.7),(0,-292,10,8.2)]):
 p=V((x,y,z))
 for j in range(3):
  a=.71+j*.042;d=.78-j*.049 if i<2 else .77-j*.13
  roundel(p,-Y,[(r*(a-.1),r*(d+.09)),(r*a,r*(d+.09)),(r*a,r*d),(r*(a-.154),r*d*.94)],C([graph,slate,bronze]),64)
 if i>1:
  rod(p-Y*r*.32,p-Y*r*.53,r*.24,slate,32,r*.08)
  roundel(p,-Y,[(.49*r,.18*r),(.57*r,.22*r),(.57*r,.13*r),(.42*r,.12*r)],ink,32)
 for j in range(7):
  t=j*tau/7;u=X*cos(t)+Z*sin(t)
  a=p+u*r*.959-Y*r*.69
  light('尾缘反照',a-Y*r*.32,a,r*r*U(.39,2.45),(.106,.452,1),r*.32)
  if i<2:
   rod(a+u*.08*r,a+u*.079*r+Y*r*.68,.033*r,bronze,10)
   rod(a,a+u*.12*r,.071*r,graph,10)
end('喷管   /   扩张段',.063,eq)
# lock connectors
for y,x in [(40.05,55.65),(46,55.33),(44.74,55.68),(30.5,57.28)]:
 p=V((x,y,-5.56))
 box(x-.12,y,-5.6,.39,.61,.79,ink,.06)
 for l,h,r,m in [(-.24,.13,.27,slate),(.12,.23,.214,gold),(.23,.36,.179,rubber),(.36,.46,.143,alu)]:
  rod(p+X*l,p+X*h,r,m,16)
 tube([p+X*.44,p+X*.53-Z*.07,p+X*.47-Z*.24,p+X*.14-Z*.34,p-Z*.05],.082,rubber,12)
 for j in [-1,1]:
  rod(p+Y*.239*j+Z*.278,p+X*.13+Y*.239*j+Z*.278,.053,alu,8)
for y,x,w in [(34.7,59.6,2.53),(36.6,59.42,1.08),(48.6,56.48,1.85),(28,57.1,1.48)]:
 for j in [-1,1]:
  yy=y+j*w*.38
  p=V((x+.48,yy,-6.79));roundel(p,X,[(.131,.175),(.163,.175),(.163,.114),(.1,.114)],slate,20)
  for i in range(5):
   a=p+(Z*cos(tau*i/5)+Y*sin(tau*i/5))*.068
   rod(a+X*.146,a+X*.185,.023,ink,8)
  box(x+.725,y+j*(w*.5-.08),-6,.067,.096,.99,alu,.011)
  for z in [-6.41,-5.63]:box(x+.71,y+j*(w*.5-.09),z,.18,.18,.18,graph,.04)
 for i in range(3):
  z=-6.27+i*.283
  box(x+.75,y,z-.06,.074,w-.36,.116,slate)
  box(x+.79,y,z,.097,w*.61,.034,alu)
  if w>1.2:box(x+.815,y-w*.32,z,.036,.16,.106,C([pale,red,gold]))
 tube([(x-.38,y+w*.5,-5.88),(x-.38,y+w*.5+.21,-5.18),(x+.41,y+w*.5+.21,-5.18),(x+.41,y+w*.5,-5.88)],.047,alu)
for j in range(7):
 y=33.77+j*.29
 box(58.85,y,-4.97,.173,.27,.71,ink,.026)
 rod((58.976,y,-5.21),(58.857,y,-4.71),.068,C([gold,alu,red,slate]),10)
for j in range(4):
 x=59.24+j*.215
 rod((x,33.75,-5.332),(x,34.6,-5.332),.042,alu,10)
 rod((x,33.67,-5.332),(x,33.98,-5.332),.082,red if j==1 else rubber,12)
# portable gas rack
for j,y in enumerate([27.63,28.19,28.76]):
 p=V((57.15,y,-5.43));h=U(.91,1.49)
 rod(p,p+Z*h,.239,C([alu,slate,bronze]),18)
 rod(p+Z*h,p+Z*(h+.16),.239,slate,18,.104)
 rod(p+Z*(h+.16),p+Z*(h+.38),.071,bronze,14)
 rod(p+Z*.24,p+Z*.43,.25,red,18)
 rod(p+Z*(h+.36),p+Z*(h+.404),.156,gold,12)
tube([(57.51,27.4,-5.42),(57.51,27.4,-4.6),(57.51,29,-4.6),(57.51,29,-5.42)],.045,alu)
# recessed latches, work lights & hazard bands
for i in range(35):
 yy=23+i*.99
 box(65.81,yy,5.23,.65,.928,1.77,C([graph,slate,ink]),.098)
 for z in [4.78,5.74]:rod((66.03,yy,z),(66.23,yy,z),.079,alu,8)
for y in [26.3,53.8]:
 for j in range(4):
  x=52+j*.77
  rod((x,y,-7.1),(x,y,4.3),.27 if j==0 else .21,C([bronze,alu,slate]),18)
  for z in [-5.49,-1.73,2.43]:rod((x,y,z),(x,y,z+.21),.32,graph,12)
for y in [31.1,50.6]:
 for j in range(5):
  yy=y-.87+.426*j
  strut((57.53,yy-.146,-.43),(57.53,yy+.146,.71),.19,.087,ink,.016)
 for j in range(14):
  yy=y-1.23+j*.18
  box(57.58,yy,-4.2,.08,.047,.33,slate)
for y in [36.4,48.5]:
 for i in [-1,1]:
  for k in range(8):
   z=-4.36+k*.46
   box(55.49,y+2.42*i,z,.15,.53,.094,ink)
   rod((55.52,y+2.42*i,z),(55.61,y+2.42*i,z),.061,alu,8)
for i in range(135):
 x=U(56.6,64.4);y=U(25,56)
 strut((x,y,-6.996),(x+U(-.14,.14),y+U(.13,1.85),-6.996),U(.011,.039),.01,C([alu,graph,ink]))
end('机务   /   接头、锁扣与移动气瓶',.009,bay)
# painted lettering in raised outline geometry
def letters(text,pos,size,m,orient='side',name='铭牌'):
 font=b.data.curves.new(text,'FONT');font.body=text;font.align_x='CENTER';font.align_y='CENTER';font.size=size;font.extrude=.006;font.resolution_u=5;font.space_character=1.18
 o=obj(name+'  /  '+text,font,bay if size<3 else shell);font.materials.append(m);o.location=pos
 if orient=='side':o.rotation_euler=Matrix((Y,Z,X)).transposed().to_euler()
 elif orient=='deck':o.rotation_euler=Matrix((Y,-X,Z)).transposed().to_euler()
 return o
letters('03',(47.35,42.3,-1.11),1.24,pale)
letters('SERVICE   /   03',(55.44,36.4,-2.65),.263,pale)
letters('U M B I L I C A L',(55.44,48.5,-2.65),.239,pale)
letters('24',(57.87,31.1,-1.91),.44,ice)
letters('03',(57.87,50.6,-1.91),.44,ice)
for y in [36.4,48.5]:
 letters('DANGER',(55.045,y,.31),.26,graph)
 for j in range(3):letters('A / 0'+str(j+1),(55.531,y-.99+j*.99,-4.28),.154,pale)
