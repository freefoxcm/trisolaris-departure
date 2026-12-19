# recess the airlock and fit sliding seals
for j in range(4):
 x=47.8+1.76*j
 for y in [40.04,44.62]:
  box(x,y,-3,.48,.46,8.42,slate,.083)
  for i in range(3):box(x,y,-4.8+1.85*i,.8,.62,.25,alu,.038)
 box(x,42.33,.72,.41,5,.71,graph,.05)
 box(x,42.32,.34,.23,2.15,.08,W[1],.032)
 box(x,42.42,-6.87,1.72,5,.26,slate,.046)
box(47.2,42.32,-2.9,.23,4.9,7.7,slate,.1)
for y in [41.39,43.26]:
 box(47.4,y,-4.32,.3,1.76,4.9,graph,.098)
 for j in [-1,1]:box(47.563,y+j*.54,-3.11,.08,.19,1.46,W[2],.036)
light('内廊',(50,42.36,-1),(47,42,-5),436,(1,.51,.24),1.43)
for y in [40.08,44.73]:
 box(55,y,-2.9,1.15,.48,8.16,ink,.131)
 box(55.63,y,-2.87,.211,.23,7.83,alu,.039)
 for z in [-6,-5.6,-3.8,-.72,.5]:box(55.75,y,z,.18,.42,.26,bronze,.048)
for y in [36.4,48.5]:
 for yy in [-3.35,3.35]:
  rod((55.23,y+yy,-6.37),(55.23,y+yy,.86),.133,alu,16)
  for z in [-5.4,-4,-2,.04]:box(55.32,y+yy,z,.47,.44,.33,graph,.042)
 for z in [-6.22,.67,-4.95]:
  box(55.34,y,z,.2,6.13,.11,graph)
  for j in range(8):rod((55.39,y-2.67+j*.76,z),(55.51,y-2.67+j*.76,z),.052,alu,6)
 box(55.27,y,-3.95,.31,3.41,1.47,graph,.13)
 for j in range(3):
  yy=y-.99+j*.99
  box(55.458,yy,-3.95,.098,.94,1.36,slate,.051)
  box(55.52,yy,-3.61,.085,.47,.16,ink,.03)
  box(55.57,yy,-3.62,.11,.31,.061,alu)
 for yy in [-1.75,1.75]:
  box(55.48,y+yy,-1.52,.29,.32,1.8,ink,.05)
  rod((55.67,y+yy,-2),(55.67,y+yy,-1.1),.092,gold,14)
  for z in [-2,-1.1]:rod((55.38,y+yy,z),(55.67,y+yy,z),.089,alu,12)
for y in [31.1,50.6]:
 for z in [-.74,-2.92]:
  box(57.51,y,z,.24,1.54,.95,ink,.071)
  for j in range(6):box(57.66,y-.55+j*.218,z,.13,.087,.72,alu)
 for j in [-1,1]:
  tube([(57.4,y+j*.88,1),(57.72,y+j*.88,.76),(57.72,y+j*.88,-3.67),(57.4,y+j*.88,-4)],.081,bronze)
 for j in range(3):box(57.44,y-.51+j*.52,.17,.12,.39,1.26,slate,.037)
 for z in [-5,-5.32,-5.64,-5.96]:
  box(57.28,y,z,.22,1.74,.26,slate)
  box(57.45,y,z,.19,1.59,.12,graph)
end('三号闸   /   内廊与导轨',.018,bay)
# disperse the bright rings with floating shutters attached to the inner nozzle
cyan.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=3.7
for i,(x,y,z,r) in enumerate([(50,-287,0,21),(-50,-287,0,21),(15,-286,-10,11.7),(-15,-286,-10,11.7),(0,-292,10,8.2)]):
 p=V((x,y,z))
 for j in range(7 if i<2 else 0):
  t=j*tau/7;u=X*cos(t)+Z*sin(t);v=X*sin(t)-Z*cos(t)
  a=p+u*r*.53-Y*r*.44
  rim(a,u*r*.234,v*r*U(.038,.078),-Y*r*U(.05,.099),C([alu,slate,graph]),.17)
  if j%3==0:rod(p+u*r*.84-Y*r*.58,p+u*r*.546-Y*r*.5,r*.038,bronze,9)
  a=p+u*r*1.045
  rim(a,u*r*.12,v*r*.17,Y*r*1.14,C([graph,slate,graph]),.18)
 for j in range(5):
  t=j*tau/5;u=X*cos(t)+Z*sin(t)
  light('折回光',p+u*r*.48-Y*r*.39,p+u*r*.97-Y*r*.52,r*r*U(.52,1.71),(.12,.47,1),r*.31)
end('尾壁   /   错齿热屏',.048,eq)
# deck plumbing, cable troughs and secondary surfaces
for sg in [-1,1]:
 for j in range(5):
  x=sg*(26+j*2.16)
  tube([(x,-108,34),(x,-82,41-j*.75),(x*.82,-62,40-j*1.4),(x*.66,-13,34-j*1.62),(x*.48,23,29-j*1.3),(x*.48,39,21)],.95 if j%2 else .73,C([graph,bronze,alu]),14)
  for y in [-72,-70,-48,-27,-5,13]:
   u=(y+82)/105;xx=x*(1-.52*u);z=41-u*12-j*1.13
   strut((xx,y,z-7),(xx,y,z+.52),1.25,1.6,slate,.17)
 for j in range(17):
  y=-175+j*4.26
  box(sg*30,y,50.31,2.8,4,1.14,C([graph,slate,ash]),.46)
  box(sg*30,y,51.01,1.83,3,.34,ink,.26)
  if j%4:box(sg*30,y,51.21,.7,2,.13,C([alu,graph,W[2]]))
 for x in [25.5,32.5]:
  rod((x*sg,-168,51.28),(x*sg,-120,51.28),.12,alu)
  for y in range(-168,-119,3):rod((x*sg,y,49),(x*sg,y,51.31),.1,slate)
 for j in range(13):
  y=-175+j*6.77
  for x in [41,79]:
   z=41.4 if x>50 else 40.9
   box(sg*x,y,z,4.14,6.33,2.9,C([graph,ash,slate]),.44)
   box(sg*x,y,z+1.55,3.51,5.26,.37,graph,.41)
   for k in range(3):box(sg*x,y-1.1+k*1.24,z+1.79,2.85,.67,.21,C([slate,alu,graph]),.17)
 for i in range(0):
  x=sg*U(11,17);y=U(-258,-215);z=38+(y+247)*.41
  box(x,y,z,U(2,5),U(2,7),U(3,6),C([slate,graph,ash]),.62)
end('背脊   /   检修路、阀组与分支',.041,eq)
sun=s.objects['Sun'];sun.rotation_euler=V((.56,-.81,-.46)).to_track_quat('-Z','Y').to_euler();sun.data.energy=10.7
for o in s.objects:
 if o.type=='LIGHT' and o.data.type=='SUN' and o!=sun:o.data.energy*=.68
s.view_settings.exposure=-.05
