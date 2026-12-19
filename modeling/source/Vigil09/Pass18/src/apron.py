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
 tab(0,9.07,-4.96,25.5,11.76,4.62,bulk,.48)
 tab(-6.17,1.69,-3.52,13.05,3.52,3.58,bulk,.11)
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
 tab(-2.77,8.81,-.226,9.3,5.77,.113,letterwall,.34)
 sign('C 04' if sg<0 else 'C 05',-3.74,9.23,-.103,1.93,mark)
 sign('UPPER  DECK',-3.78,7.74,-.102,.38,mark)
 tab(.317,8.89,-.139,.442,5.63,.036,ochre)
 for i in range(4):
  tab(.317,7.41+i*.396,-.104,.48,.063,.022,steel,.018)
 for x in [3.99,7.31]:
  tab(x,8.06,-.64,3.16,4.49,.52,graph,.22)
  tab(x,8.14,-.17,2.97,4.09,.162,matt,.185)
  if x<5:
   for j in range(7):tab(x,6.76+.46*j,-.04,2.71,.231,.206,slate,.048)
  else:
   tab(x,8.08,-.052,2.81,3.99,.118,blued,.213)
   tab(x,8.11,.066,1.31,2.18,.142,steel,.079)
   for j in [-1,1]:
    tab(x+.47*j,8.11,.208,.084,.763,.134,brass,.033)
   sign('R7',x,9.61,.084,.319,ice)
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
 for x in [-7.06,1.42]:
  for y in [6.24,11.21]:joint(x,y,-.114,.098)
 for i in range(53):
  x=C([-6.95,-6.4,.32,.71,1.07])+U(-.25,.28)
  stain(x,U(6.38,11.14),U(.015,.062),U(.049,.234),-.101,C([graph,slate,oxide]))
 for k in [-1,1]:
  tab(-2.78,8.81+2.56*k,-.118,8.21,.046,.029,graph)
 for x in [-6.89,1.27,4.83,7.44]:
  for j in range(9):
   stain(x+U(-.16,.16),U(5.72,6.05),U(.017,.146),U(.12,.67),-.323,C([matt,oxide,smoke]))
 # Soot and seal wear fall away from the jamb.
 for j in range(92):
  x=1.82+C([-1,1])*U(1.153,1.489)
  tab(x,U(.17,2.53),.594,U(.01,.081),U(.024,.205),.011,C([silver,matt,graph,silt]),.004)
 end(('左舷' if sg<0 else '右舷')+'   /   舱门、标记与排气廊',.008,hab)
 reframe((sg*19.69,-130,53.422),X,Y)
 tab(0,-3,-1.69,6.282,43.78,1.656,foot,.933)
 tab(0,-3,-.066,6.11,43.43,.086,tread,.83)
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
# The worksite is generated separately.
