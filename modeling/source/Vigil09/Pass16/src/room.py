# A working watch room extending to an enclosed lobby eight metres inboard.
floor=69.925
neutral=mat('乳白工作灯',(.98,.874,.658),.1,.37,2.64)
panel=mat('暗绿状态灯',(.176,.381,.274),.16,.26,.78)
dash=mat('琥珀刻度',(.881,.39,.081),.12,.42,.94)
clay=mat('暖灰织座',(.114,.067,.035),.24,.8)
wall([(69.88,16.3,-143,-115,2.61),(73.32,16.3,-143,-115,2.61),(74.24,17.6,-144,-114,2.87)],smoke)
wall([(69.914,28.2,-143,-111.38,4.01),(69.999,28.2,-143,-111.38,4.01)],matt)
box(0,-127,73.92,30.9,35.1,.33,graph,4.1)
for sg in [-1,1]:
 # Bulkhead architecture and receding cross partitions.
 for y,dy,m in [(-138,4.15,slate),(-132,6.1,putty),(-125.2,4.6,field),(-116.1,5.02,putty)]:
  box(sg*8.33,y,71.93,.54,dy,4.13,m,.13)
  box(sg*8.74,y,72.52,.43,dy-.41,.974,smoke,.08)
  box(sg*8.65,y,70.27,.33,dy,.62,steel,.05)
  if y==-132:
   box(sg*8.98,y,72.59,.11,3.1,.38,dash,.046)
 for yy in [-139.5,-127.86,-112.51]:
  box(sg*12,yy,71.87,7.12,.34,4.13,steel,.111)
  box(sg*15.41,yy,71.97,.48,.68,4.21,putty,.08)
  box(sg*15.48,yy,71.14,.5,.701,.261,tape,.07)
  box(sg*14,yy,73.66,9.83,.62,.55,slate,.112)
 for yy in [-121.5,-135.4]:
  for a in [-1,1]:
   box(sg*9,yy+a*1.28,71.43,.71,.39,3.08,alloy,.122)
  box(sg*9,yy,72.87,.79,2.8,.51,alloy,.17)
  box(sg*9.43,yy,72.68,.181,1.98,.086,neutral)
  box(sg*8.68,yy+.58,71.41,.17,.844,2.67,side,.041)
 # Recesses in the ceiling and instruments hung from the roof.
 for x0,y,sz in [(12.35,-133,5.84),(14.61,-119.66,4.11),(15.35,-138.47,1.4)]:
  box(sg*x0,y,73.58,.91,sz,.38,matt,.11)
  box(sg*x0,y,73.39,.62,sz-.62,.078,neutral,.074)
 for x0 in (10.3,11.2,16.7):
  rod((sg*x0,-142,73.56),(sg*x0,-113,73.56),.168,brass if x0==11.2 else steel,10)
 # Actual diffused light falls on desks, floor and the inner doors, not on the glazing.
 for i,(x0,yy,target,pwr,clr) in enumerate([(13,-134,-133,320,(1,.667,.383)),(14.74,-119.8,-118.7,428,(1,.902,.738)),(10.21,-122.6,-124,103,(.59,.719,.8)),(16.5,-126.4,-125,129,(1,.547,.28))]):
  light('值班室   /   内装漫射', (sg*x0,yy,73.25),(sg*11.4,target,70.5),pwr if sg<0 else pwr*.56,clr,2.34,1.46)
 for y in [-140,-134.4,-118.61]:
  box(16.17*sg,y,71.89,.34,.56,4.2,matt,.1)
  box(16.17*sg,y,71.87,.387,.6,.19,amber,.06)
for x in [-7.5,-1.8,4.7]:
 box(x,-114.9,71.93,3.47,.52,4.1,side,.104)
 box(x,-114.47,71.5,2.26,.43,3.02,ink,.08)
 box(x-.31,-114.22,71.37,1.57,.18,2.83,alloy,.1)
 box(x,-114.02,72.92,1.75,.19,.15,neutral)
for x,y,clr,pwr in [(-8,-108,(1,.729,.477),353),(1,-109,(.64,.807,1),135),(8,-106,(1,.612,.368),279)]:
 light('值班室   /   前窗顶灯',(x,y,73.42),(x,y-3,70.42),pwr,clr,3,1.4)
 box(x,y,73.67,4.21,.96,.32,graph,.096)
 box(x,y,73.48,3.47,.31,.079,neutral,.06)
end('内装   /   主廊、横隔墙、顶灯与舱门',.032,inside)
# Work islands turn the corner with the window. Some chairs are drawn back.
def station(x,y,az,w,chairs,mode):
 a=V((x,y,69.945));along=X*cos(az)+Y*sin(az);out=Z.cross(along)
 def A(h,d,z):return a+along*h+out*d+Z*z
 def unit(h,d,z,ww,dd,hh,m,c=.05):
  rim(A(h,d,z),along*ww,out*dd,Z*hh,m,c)
 unit(0,0,0,w-.44,.89,.94,steel,.17)
 unit(0,0,.92,w,1.33,.172,putty,.177)
 unit(0,.48,1.11,w-.31,.247,.431,coal,.052)
 for t0 in ([-.27,0,.25] if w>4.5 else [-.21,.175]):
  h=t0*w
  unit(h,.041,1.064,.14,.21,.62,matt)
  rim(A(h,.16,1.59),along*1.11,(Z+out*.21)*.738,out*.119,graph,.082)
  if mode and U(0,1)<.8:
   unit(h,-.13,1.11,.91,.28,.052,panel if mode==1 else dash)
   unit(h,.293,1.41,.8,.06,.06,neutral)
  for i in range(3):
   unit(h-.28+.22*i,-.482,1.099,.082,.056,.036,dash if i==1 else slate)
 for h,d in chairs:
  rod(A(h,d,0),A(h,d,.61),.127,slate,10)
  rod(A(h,d,0),A(h,d,.12),.412,matt,16)
  unit(h,d,.5,.741,.722,.216,clay,.116)
  rim(A(h,d-.31,.51),along*.709,out*.19,Z*.926-out*.14,coal,.088)
  unit(h,d-.46,1.47,.57,.27,.26,clay,.085)
  for k in [-1,1]:unit(h+k*.38,d,.77,.084,.607,.112,side)
station(-16.54,-116.34,pi/2,5.86,[(-1.36,-1.31),(1.27,-1.71)],1)
station(-16.24,-125.65,pi/2,4.42,[(.39,-1.35)],2)
station(-16.4,-135.2,pi/2,3.39,[(-.31,-1.43)],0)
station(16,-128.7,-pi/2,6.71,[(1.3,-1),(-1,-1.42)],1)
station(16,-116,-pi/2,4.73,[(0,-1.48)],0)
station(-6.7,-104.22,0,5.71,[(-1.32,-1.44),(.86,-1.18)],1)
station(1,-104.47,0,5.08,[(.36,-1.95)],0)
station(7.8,-104.49,0,3.87,[(-.7,-1.48)],2)
station(-12,-110.62,.49,4.75,[(0,-1.54)],1)
end('内装   /   错位工作席、椅背与仪表',.016,inside)
