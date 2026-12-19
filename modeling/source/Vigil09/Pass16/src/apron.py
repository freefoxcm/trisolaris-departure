# Recessed access passage. 1.1 metre guard, interrupted at the transfer landing.
random.seed(3681)
for sg in (-1,1):
 reframe((sg*17.64,-130,53.42),sg*Y,Z)
 def door(x,opened):
  tab(x,1.7,-2.66,4.36,3.4,.303,ink,.15)
  for k in [-1,1]:
   tab(x+1.31*k,1.455,-2.31,.497,2.91,2.71,slate,.121)
   tab(x+1.41*k,1.46,.362,.236,2.88,.231,steel)
   tab(x+1.41*k,1.57,.586,.237,.47,.03,tape)
   r=loc(x+k*1.44,.47,.61)
   tube([r,r+n*.2+Z*.13,r+n*.2+Z*1.39,r+Z*1.52],.052,brass,10)
  tab(x,2.87,-2.34,3.47,.427,2.94,steel,.133)
  tab(x+.53*opened,1.344,-.17,2.16,2.678,.292,field,.239)
  tab(x+.53*opened,1.43,.105,1.877,2.14,.091,side,.184)
  tab(x+.53*opened,1.93,.191,.868,.54,.081,ink,.127)
  tab(x+.53*opened,1.93,.268,.698,.396,.026,glass,.084)
  tab(x+.53*opened,1.93,.263,.65,.36,.009,W[2],.082)
  tab(x+.53*opened-.61,1.14,.192,.099,.446,.191,brass)
  tab(x,2.71,.518,1.79,.211,.58,smoke)
  tab(x,2.598,.714,1.47,.041,.319,neutral,.016)
  tab(x,0,-2.38,2.73,.109,3.55,steel)
  for j in range(4):tab(x,.071,.14+.28*j,2.27,.058,.169,slate,.017)
  light('通道   /   门楣灯',loc(x,2.51,.954),loc(x,.34,1.43),76,(1,.667,.327),1.5,.303)
  if opened:
   tab(x-.48,1.28,-2.33,.73,2.18,.075,putty)
   tab(x-.55,2.27,-1.66,.56,.086,.83,neutral)
   light('通道   /   暖舱',loc(x-.62,2.39,-1.33),loc(x-.69,1,-1.5),57,(1,.571,.22),.74)
   for j in range(3):line(x-1.01+.11*j,.27,x-1.01+.11*j,2.15,-1.38,.044,brass)
 # recessed wall leaves a real opening; the lower plate is supported under the passage
 tab(0,9.07,-4.96,25.5,11.76,4.62,steel,.48)
 tab(-6.17,1.69,-3.52,13.05,3.52,3.58,side,.11)
 tab(8.17,1.69,-3.52,9.77,3.52,3.59,matt,.15)
 tab(0,0,-.14,26.55,.26,1.51,matt)
 door(1.82,1 if sg<0 else 0)
 tab(2,3.63,-.43,21.11,.617,.73,graph)
 for j in range(3):
  y=4.34+j*.354
  tube([loc(-10,5.44,-.57),loc(-8.77,y,.056),loc(6,y,.04),loc(8.01,y-.93,.036),loc(9.08,3.68,-1.1)],.118,[graph,brass,slate][j])
 for x in [-7.57,-3.62,3.79,6.6]:
  tab(x,4.58,-.441,.311,1.52,.78,steel)
  joint(x,4.15,.33);joint(x,5.09,.33)
 # continuous service wall with faded zone markings and a separate louvred trunk
 tab(-2.7,8.81,-.41,9.73,6.12,.207,blued,.42)
 tab(-2.77,8.81,-.226,9.3,5.77,.113,steel,.34)
 sign('C 04' if sg<0 else 'C 05',-3.74,9.23,-.103,2.27,ice)
 sign('UPPER  DECK',-3.78,7.74,-.102,.38,ice)
 tab(.317,8.89,-.139,.442,5.63,.036,amber)
 for i in range(4):
  tab(.317,7.41+i*.396,-.104,.48,.063,.022,steel,.018)
 for x in [2.61,6.23]:
  tab(x,8.06,-.64,3.16,4.49,.52,graph,.22)
  tab(x,8.14,-.17,2.97,4.09,.162,matt,.185)
  for j in range(7):tab(x,6.76+.46*j,-.04,2.71,.231,.206,slate,.048)
 for x in [-5.74,-1.37]:
  tab(x,1.64,.047,3.5,2.52,.127,steel,.181)
  tab(x,1.64,.137,3.31,2.38,.139,field,.148)
  tab(x,2.35,.267,2.93,.691,.11,matt)
  for j in range(3):tab(x,2.14+j*.181,.354,2.51,.092,.106,slate,.035)
  for a in [-1,1]:
   for c0 in [-1,1]:joint(x+1.38*a,1.53+.806*c0,.289)
  sign('13' if x<-3 else '14',x,1.43,.29,.41,ice)
 sign('C4',3.86,2.15,.084,.513,ice)
 tab(3.92,1.45,.068,.435,.68,.196,tape)
 tab(3.92,1.55,.24,.32,.25,.07,seal if 'seal' in globals() else coal)
 for j in range(260):
  x=U(-7,1.72);y=U(6.61,11.4)
  tab(x,y,-.106,U(.025,.089),U(.07,.417),.016,C([blued,graph,side,seam]),.008)
 # Soot and seal wear fall away from the jamb.
 for j in range(92):
  x=1.82+C([-1,1])*U(1.153,1.489)
  tab(x,U(.17,2.53),.594,U(.01,.081),U(.024,.205),.011,C([silver,matt,graph,silt]),.004)
 end(('左舷' if sg<0 else '右舷')+'   /   舱门、标记与排气廊',.008,hab)
 reframe((sg*19.69,-130,53.422),X,Y)
 tab(0,-3,-1.69,6.282,43.78,1.656,steel,.933)
 tab(0,-3,-.066,6.11,43.43,.086,side,.83)
 for x0,m in [(2.36,amber),(2.65,seam),(-1.78,brass)]:
  tab(sg*x0,-3,.014,.119,41,.029,m,.018)
 for j in range(8):
  yy=-21.79+5.191*j
  tab(.41*sg,yy,.011,4.36,.126,.023,smoke,.011)
  for x0 in (-1.3,2.05):joint(x0*sg,yy+.31,.049,.045)
 # Two weight-bearing runners, boot scuffs and worn paint patches on the approach.
 for x0 in [.57,1.27]:
  tab(x0*sg,-1,.023,.133,34,.021,matt,.009)
 for i in range(390):
  dx=U(-1.3,2.46);dy=U(-12.5,10)
  if i<155:dx=U(-1.46,.74);dy=U(-3,-.67) if sg<0 else U(.67,3)
  if i>332:dx=U(2.28,2.431)
  a=loc(dx*sg,dy,.046)
  strut(a,a+X*U(-.186,.15)+Y*U(.076,.604),U(.025,.111),.012,C([matt,field,alu,silt,graph]),.004)
 for y1,y2 in [(-151.17,-134.83),(-132.9,-112.91)]:
  for z,r,m in [(53.61,.144,steel),(54.072,.048,graph),(54.59,.063,silver)]:
   rod((sg*22.61,y1,z),(sg*22.61,y2,z),r,m,10)
  ct=ceil((y2-y1)/2.48)
  for j in range(ct+1):
   y=y1+(y2-y1)*j/ct
   rod((sg*22.61,y,53.34),(sg*22.61,y,54.593),.056,slate,10)
   rod((sg*22.61,y,53.43),(sg*22.61,y,53.84),.113,matt,10)
   if j in [0,ct]:rod((sg*22.61,y,54.09),(sg*22.61,y,54.41),.074,tape,8)
 for y in [-147,-136,-128,-117]:
  strut((sg*19.26,y,50.2),(sg*22.57,y,52.81),.75,.92,graph,.145)
 end(('左舷' if sg<0 else '右舷')+'   /   磨耗步道与护栏',.005,hab)
# Hand trolley pulled up by the open hatch, lid tilted back. Coil returns to socket.
for x in [-21,-19.8]:
 for y in [-129.45,-127.8]:rod((x-.081,y,53.655),(x+.081,y,53.655),.192,coal,14)
box(-20.4,-128.62,54.013,1.51,2.23,.641,graph,.093)
box(-20.4,-128.62,54.343,1.55,2.29,.16,tape,.082)
box(-20.4,-128.62,54.422,1.43,2.16,.047,coal,.064)
rim((-19.46,-128.62,55.04),Y*2.22,(Z+X*.273)*1.387,X*.13,tape,.076)
rim((-19.54,-128.62,55.04),Y*1.99,(Z+X*.273)*1.17,X*.16,matt,.06)
for i in range(4):box(-20.52,-129.31+i*.33,54.518,.858-.109*i,.135,.121,brass,.048)
tube([(-18.16,-133.85,54.78),(-18.63,-134.41,53.61),(-19.24,-134.1,53.55),(-20,-132.41,53.55),(-19.02,-131.27,53.55),(-19.04,-130.1,53.55),(-20.57,-129.54,53.81)],.064,coal)
for i in range(3):
 pts=[(-20.52+cos(j*tau/26)*(.61+i*.088),-130.86+sin(j*tau/26)*(.53+i*.093),53.54+.046*i) for j in range(27)]
 tube(pts,.047,coal,8)
# Fabric thermal blanket droops over the rail, folded over at the crest.
rows=[]
for j in range(38):
 t0=j/37;yy=-139.51+2.25*t0;u=.044*cos(yy*9)+.023*sin(t0*33);a=.113*sin(yy*2.44)
 outer=[(-22.41+u,53.87+a),(-22.47+u,54.24),(-22.52,54.61),(-22.57,54.68),(-22.65,54.68),(-22.71,54.59),(-22.78+u,54.21),(-22.84+u*1.51,53.73+a)]
 rows.append([(x,yy,z) for x,z in outer]+[(x+(.022 if k>4 else -.022),yy,z-.019) for k,(x,z) in reversed(list(enumerate(outer)))])
loft(rows,linen)
end('外廊   /   打开的小车、回线和隔热毡',.006,hab)
