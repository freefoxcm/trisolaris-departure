# nozzles, annular cavities, cooling fins
for i,(x,y,z,r) in enumerate([(50,-287,0,21),(-50,-287,0,21),(15,-286,-10,11.7),(-15,-286,-10,11.7),(0,-292,10,8.2)]):
 P=V((x,y,z));d=-Y
 def ring(a,b,r1,r2,m,lip=.015):
  roundel(P,d,[(a*r,r1*r),((b-lip)*r,r1*r),(b*r,(r1-lip)*r),(b*r,r2*r),(a*r,r2*r)],m,48)
 rod(P+Y*r*2.25,P-Y*r*.025,r*.92,ink,64)
 for a,b1,h,l,m in [(-.87,.18,1.04,.73,graph),(.11,.31,1.06,.78,slate),(.23,.65,.93,.74,ink),(.42,.52,.97,.83,bronze),(.62,.71,.95,.78,alu),(.68,.77,.91,.813,graph),(.1,.26,.705,.52,alu),(.08,.38,.55,.41,ink),(.32,.45,.54,.42,slate),(.41,.47,.49,.43,bronze),(.06,.2,.39,.24,graph),(.13,.21,.34,.27,cyan),(.1,.16,.78,.65,cyan),(.24,.28,.68,.6,graph),(.01,.08,.28,.125,cyan)]:ring(a,b1,h,l,m)
 rod(P,P-Y*.116*r,r*.23,cyan,48)
 for j in range(40 if i<2 else 24):
  t=j*tau/(40 if i<2 else 24);u=X*cos(t)+Z*sin(t);v=X*sin(t)-Z*cos(t)
  a=P+u*r*.968-Y*r*.28;b0=P+u*r*.931-Y*r*.635
  rim(a,u*r*.116,v*r*(.121 if i<2 else .18),b0-a,C([ash,slate,slate,graph]),r*.018)
  if j%4==1:rod(a+u*r*.06,b0+u*r*.055,.027*r,bronze,8)
  a=P+u*r*.735-Y*r*.175
  rim(a,u*r*.107,v*.029*r,-Y*.49*r+v*.079*r,slate)
  if j%3==0:rod(P+u*r*.51-Y*r*.213,P+u*r*.69-Y*r*.233,r*.022,ink,8)
 for j in range(8):
  t=(j+.5)*tau/8;u=X*cos(t)+Z*sin(t)
  a=P+u*r*1.02;strut(a+Y*.88*r,a-Y*.18*r,.15*r,.19*r,C([ash,slate,graph]),.4)
 light('离子反射',P-Y*r*.87,P,r*r*118,(.092,.46,1),r*.74)
 end('推进舱   /   '+str(i+1),.042,eq)
# terraced bridge
for j,(z,x,y,w,l,h,c) in enumerate([(46,0,-147,63,105,10,12),(56,0,-139,49,78,9,9),(65,0,-129,42,58,9,10),(74,0,-123,48,45,6,8)]):
 rib([(z,x,y,w,l,c),(z+h-2.3,x,y+3,w-6,l-7,c-2)],graph)
 rib([(z+h-2.6,x,y+3,w-5,l-6,c-2),(z+h-.84,x,y+3,w-.6,l-1,c)],glass)
 rib([(z+h-1,x,y+3,w,l,c),(z+h+.3,x,y+3,w+1.5,l+.8,c),(z+h+.84,x,y+3,w-.57,l-1,c)],ash if j in (0,3) else slate)
 for sg in [-1,1]:
  for i in range(floor((l-2*c-4)/2.52)):
   yy=y+3-l/2+c+2.3+i*2.52
   box(sg*(w/2-1),yy,z+h-1.56,.52,1.64,.76,C(W+[glass]*3),.12)
  for i in range(3):
   yy=y-l*.23+i*l*.235
   strut((sg*w*.47,yy,z),(sg*(w*.5-1),yy+3,z+h),1.17,1.49,graph,.32)
 for i in range(int((w-2*c-3)/2.52)):
  xx=x-w*.5+c+2.66+i*2.52
  box(xx,y+l/2+2,z+h-1.58,2,.5,.87,C(W+[glass]))
end('舰桥   /   分层观测窗',.07,hab)
rib([(80,0,-126,40,38,7),(82,0,-128,36,33,6)],slate)
box(0,-131,82.12,5,24,.45,gold,.32)
for i,(x,y,h,r) in enumerate([(0,-154,37,2.4),(-14,-134,16,.84),(13,-136,11,1.12),(8,-116,5,.56),(-9,-122,8,.41),(-22,-168,18,1.21),(21,-165,13,.6)]):
 z=80 if i<5 else 55
 rod((x,y,z-7),(x,y,z+2),3*r,graph,12,1.72*r)
 rod((x,y,z+1.8),(x,y,z+h*.71),r,ash,12,r*.54)
 rod((x,y,z+h*.64),(x,y,z+h),r*.41,alu,10,r*.16)
 for j in range(3):
  az=z+h*(.26+j*.19);box(x,y,az,r*(5-j),r*1.77,r*.56,graph,.22)
 rod((x,y,z+h-.19),(x,y,z+h+.42),.38,nav,8)
 if i==0:
  for sg in [-1,1]:
   strut((x,y,z+20),(sg*9,y,z-2),1.1,1.2,alu,.18)
   box(sg*9,y,z+18,17,2,1.6,slate,.34);box(sg*13,y,z+19,6,1.44,2,ice,.24)
end('桅顶   /   天线与航灯',.043,hab)
# deck landmarks
for sg in [-1,1]:
 for i in range(2):
  x=sg*(53+13*i);y=-173
  box(x,y,42.38,11,34,1.31,ink,1.42)
  for j in range(13):
   box(x,y-14.3+2.33*j,43.23,9.61,1.32,.94,graph if i else slate,.24)
 for y,z in [(-151,42.38),(-197,42.12)]:
  box(sg*60,y,z,26,2,.82,bronze,.38)
 for y in [-125,-115]:
  box(sg*67,y,41.1,36,4,.9,gold,.33)
 for x,y,z,r in [(30,-92,41,5),(26,-221,35,4),(45,67,27,3)]:
  p=V((x*sg,y,z));rod(p-Z*5,p+Z,r,graph,32);rod(p,p+Z*1.8,r*.87,slate,32,r*.71)
  roundel(p,Z,[(1.8,r*.63),(2,r*.63),(2,r*.47),(1.8,r*.47)],ice,32)
end('热控   /   百叶与检修孔',.062,eq)
