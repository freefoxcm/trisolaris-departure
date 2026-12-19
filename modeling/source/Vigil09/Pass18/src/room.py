# A working watch room extending to an enclosed lobby eight metres inboard.
floor=69.925
coffee=mat('咖啡',(.047,.022,.011),.06,.22)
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
 # Recessed knee space, bolsters, different work surfaces for chart and comms desks.
 unit(0,0,0,w-.54,.77,.26,ink,.121)
 for off in [-1,1]:
  unit(off*(w*.5-.47),0,.127,.52,1.08,.87,side,.098)
  unit(off*(w*.5-.47),.542,.212,.29,.065,.712,steel,.084)
 unit(0,.213,.18,w-.48,.52,.676,steel,.092)
 unit(0,0,.849,w,1.42,.137,side if mode else putty,.156)
 unit(0,.67,.875,w-.42,.101,.048,brass)
 for j in range(int(w/1.29)):
  u=-w*.5+1.03+j*1.16
  unit(u,.488,.534,1.076,.082,.26,smoke,.047)
  unit(u,.53,.625,.996,.04,.049,bronze)
 if mode==2:
  # A raised, canted chart table with drafting mat, one lamp and a lower operator seat.
  rim(A(0,0,1.21),along*(w-.35),(out+.26*Z)*1.22,Z*.163,slate,.121)
  rim(A(-.62,-.02,1.369),along*(w-.75)*.56,(out+Z*.26)*1.09,Z*.021,putty,.043)
  for j in [-1,1]:
   rod(A(j*1.07,.32,.9),A(j*1.07,.34,1.34),.082,brass,10)
  tube([A(1.49,.34,1.39),A(1.49,.34,1.96),A(1.1,.14,2.26),A(.73,.04,2.18)],.054,slate)
  unit(.69,.045,2.09,.547,.297,.156,steel)
  unit(.69,.049,2.059,.495,.252,.051,neutral)
  light('海图台   /   阅读灯',A(.69,.044,2.036),A(.36,.042,1.45),13,(1,.698,.389),.46,.21)
  screens=[(-1.33,-.039,1.55,.77,.584,-.12)]
 elif not mode:
  screens=[(.53,.04,1.68,.976,.87,-.26)]
  unit(-.71,.1,.98,.849,.71,.571,graph,.098)
  unit(-.71,.47,1.19,.723,.038,.226,side)
  unit(-.71,.49,1.35,.69,.062,.041,dash)
  for j in range(2):unit(-.71,.11,1.57+j*.147,.616,.53,.121,linen)
 else:
  screens=[(-1.66,-.07,1.694,1.107,.733,.41),(-.36,.037,1.829,1.257,.771,.045),(1.739,-.01,1.63,.84,.943,-.47)]
  unit(.87,0,.984,.543,.893,.23,graph)
  unit(.87,.45,1.09,.419,.038,.079,panel)
 for k,(h,d,z,ww,hh,tilt) in enumerate(screens):
  q0=along*cos(tilt)+out*sin(tilt);f0=out*cos(tilt)-along*sin(tilt);O=A(h,d,z)
  unit(h,d,.968,.51,.54,.119,matt)
  rod(A(h,d+.12,1.03),O+f0*.136,.051,alu,10)
  rim(O-f0*.069,q0*ww,(Z+f0*.162)*hh,f0*.147,steel if (k+mode)%2 else side,.072)
  rim(O+f0*.061,q0*ww*.69,(Z+f0*.162)*hh*.737,f0*.101,matt,.044)
  rim(O-f0*.095,q0*(ww-.081),(Z+f0*.162)*(hh-.072),f0*.041,panel if mode else coal,.021)
  for j in range(3):
   rim(O+f0*.158+Z*(.063*j+.04),q0*ww*.46,Z*.029,f0*.036,graph,.008)
  rim(O+f0*.142-Z*.147,q0*.213,Z*.057,f0*.046,ice,.009)
  tube([O+f0*.181,O+f0*.298-Z*.171,A(h+.09,d+.413,1.141),A(h+.21,d+.34,.968)],.028,coal,8)
 if mode!=2:
  rod(A(-.14*w,.28,.972),A(-.14*w,.28,1.218),.106,putty,16)
  rod(A(-.14*w,.28,1.217),A(-.14*w,.28,1.224),.086,coffee,16)
 for h,d in chairs:
  rod(A(h,d,0),A(h,d,.61),.127,slate,10)
  rod(A(h,d,0),A(h,d,.12),.412,matt,16)
  unit(h,d,.5,.741,.722,.216,clay,.116)
  rim(A(h,d-.31,.51),along*.709,out*.19,Z*.926-out*.14,coal,.088)
  unit(h,d-.46,1.47,.57,.27,.26,clay,.085)
  for k in [-1,1]:unit(h+k*.38,d,.77,.084,.607,.112,side)
for y,power,col in [(-117.91,112,(1,.762,.538)),(-125.6,51,(1,.828,.69)),(-135,71,(.71,.83,1))]:
 light('外窗   /   隐藏灯槽',(-18.55,y,73.39),(-16.37,y,71.27),power,col,1.16,2.63)
for y in [-120,-133]:
 tube([(-17.61,y,73.64),(-17.61,y,72.8),(-17.25,y,72.2),(-17.25,y,70.27)],.044,alu)
 rod((-17.65,y,73.05),(-17.66,y,72.55),.107,bronze,10)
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
