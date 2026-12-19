# starboard lock. floor datum -7
for sg in (-1,1):
 box(sg*42,40,-1,6,68,17,ink,1.4)
 for i in range(14):
  y=9+4.79*i
  if 38<y<47:continue
  box(sg*50,y,-1,2,4.59,14,C([slate,graph]),.28)
  for j in range(4):box(sg*51,y,3.5-j*.43,.38,4,.25,alu if j==1 else graph,.058)
 for y in [11,19,61,69]:
  strut((sg*55,y,-11),(sg*54,y,8),6,3.7,slate,.63)
  strut((sg*61,y,-11),(sg*59,y,8),3.8,2.36,ash,.61)
  box(sg*62,y,-1,1.5,1.85,8,graph,.21)
  box(sg*62.78,y,0,.26,.83,2,cyan,.08)
 if sg<0:
  for y in [29,51]:box(-55,y,-1,12,19,14,slate,2);box(-61,y,0,1,14,9,graph,.4)
  for i in range(14):box(-62,26+i*2,-1,1.1,1.6,7,ash,.42)
 end('气闸   /   '+('右' if sg>0 else '左')+'舷承压框',.075,bay)
box(56,40,-7.74,22,50,1.21,graph,1.6)
for j in range(16):
 y=17.5+j*3
 for i in range(4):
  x=52.6+i*4
  box(x,y,-7.12,3.95,2.96,.24,C([slate,slate,graph]),.09)
 for x in [56,63.8]:
  box(x,y,-6.991,.28,2.97,.036,gold)
  box(x+.37,y,-6.994,.078,2.97,.03,pale)
 if j%3==1:box(66.63,y,-7,.25,1,.17,warm)
# sliding hatch, jambs and door
for y in [23.5,55.8]:
 box(56.8,y,-1,12.2,2.78,15,ink,.45)
 for x in [53,57.4,61.6]:
  box(x,y,-1,2.48,3.61,13,slate,.48)
  box(x+.76,y,-.83,1.23,3.04,10,ash,.42)
 box(63,y,-.7,1,3.25,9.62,graph,.27);box(63.54,y,-.9,.18,2.27,8.03,ash,.19)
 for z in [2.35,-4.2]:box(63.68,y,z,.26,2.48,.52,gold,.04)
 strut((65,y,-7.7),(62.1,y,-3.7),1.6,2,slate,.24)
box(46,41,-2,2,19,10,pit,.84)
for y in [31.1,50.6]:
 box(54,y,-2,5.4,2.87,11,graph,.48)
 box(56.62,y,-2,1.2,2.48,9.3,slate,.28)
 box(56.98,y,-1.1,.77,2.12,5.9,ice,.24)
 box(57.41,y,.2,.25,2.26,1.36,gold,.07)
 box(57.47,y,-1.9,.19,1.8,.58,graph,.05)
 for dz in [-4.41,1.72]:box(57.42,y,dz,.19,1.56,.21,warm)
box(54,41,2.08,6.1,19.2,2,slate,.46)
for i in range(4):box(56.6,41,2.97-i*.54,1.2,17,.39,graph,.08)
for y in [36.4,48.5]:
 box(54.4,y,-2.85,1.07,7.64,8.2,graph,.42)
 box(55,y,-2.84,.29,7.34,7.58,ash,.1)
 for z in [0,-5.7]:
  box(55.2,y,z,.28,6.81,.56,slate,.09)
  box(55.35,y,z,.11,6.22,.17,alu)
 for t in [-2.42,2.42]:
  box(55.22,y+t,-2.7,.26,.78,4.3,graph,.065)
  for j in range(8):box(55.39,y+t,-4.36+j*.46,.16,.69,.28,slate)
 box(55.21,y,-2.66,.24,3.77,.38,red,.07)
 box(55.28,y,-1.2,.28,2.8,.69,ink,.09)
 for j in range(4):box(55.435,y-1+j*.66,-1.2,.06,.54,.51,C([glass,W[2],W[1]]))
for k in range(0):
 x=52.1+k*.33;box(x,42.36,-3,.2,4.16,7.91,graph,.046)
 for z in [-4.6,-.56]:box(x+.08,42.35,z,.17,3.99,.19,bronze,.03)
box(54,42.38,-.11,1.7,4.2,.23,warm,.04)
# overhead
box(56,39,5.5,21,40,2.4,ink,.64)
for i in range(12):
 y=24.8+2.87*i;box(58,y,4.26,16,2.8,.38,graph,.09)
 for x in [57,61,64]:
  box(x,y,4.04,2.4,2.45,.26,slate,.16)
  for xx in [-.7,.7]:box(x+xx,y,3.89,.18,2,.1,alu)
for j in [0,1,2,3]:
 z=2.91-j*.32;x=61+j*1.17
 rod((x,20,z),(x,60,z),.29 if j else .39,bronze if j in (0,2) else alu,24)
 for y in [26,30,31,40,48,52]:
  rod((x,y,z),(x,y+.38,z),.53 if j==0 else .41,graph,18)
  box(x,y+.19,(4+z)/2,.23,.26,4-z,slate)
for y in [28,39,52]:
 box(59,y,3.25,2.8,4.5,.71,ink,.17)
 box(59,y,2.83,2,3.72,.24,cool if y!=39 else warm,.068)
 light('顶棚', (59,y,2.58),(57,y,-7),1740,(.59,.79,1) if y!=39 else (1,.68,.37),3,1.8)
light('门内余光',(53.95,42.3,-.53),(57,42.3,-7),1368,(1,.51,.2),3.9,1)
end('三号闸   /   轴承、半开的滑门与作业坪',.018,bay)
# work trolley & cables
for y,x,w in [(34.7,59.6,2.53),(36.6,59.42,1.08),(48.6,56.48,1.85),(28,57.1,1.48)]:
 for i in [-1,1]:
  for j in [-1,1]:
   o=V((x+i*.48,y+j*w*.38,-6.79));rod(o-X*.13,o+X*.13,.215,rubber,16);rod(o-X*.15,o+X*.15,.113,alu,16)
 box(x,y,-6.5,1.51,w,.21,ink,.085)
 box(x,y,-5.98,1.37,w-.06,.98,gold if y==34.7 else red if y==48.6 else graph,.11)
 for j in range(3):
  box(x+.7,y,-6.27+j*.283,.076,w-.21,.21,graph)
  box(x+.752,y,-6.21+j*.283,.042,w*.44,.039,alu)
 box(x,y,-5.47,1.47,w,.13,slate,.065)
 if y==34.7:
  strut((x-.68,y,-5.43),(x-.96,y,-4.4),w,.125,gold,.032)
  for i in range(8):box(x+U(-.43,.43),y+U(-.9,.9),-5.34,.21,.41,.115,C([alu,rubber,red,graph]),.04)
for y0,x0,y1,x1,off in [(34,59,40.05,55.65,2.3),(36,60,46,55.33,3.3),(48,57,44.74,55.68,1.65),(36,60,30.5,57.28,1.94)]:
 pts=[]
 for i in range(51):
  a=i/50
  pts.append((x0+(x1-x0)*a+off*sin(a*pi)+.65*sin(4*a*pi),y0+(y1-y0)*a+.42*sin(a*tau*3),-6.922+max(0,1-a*14)**2*.79+max(0,a*9-8)**2*1.36))
 tube(pts,.069,rubber if y0!=48 else gold,10)
for a,z in [(18,27),(27,36),(45,56),(56,62)]:
 for y in [a,(a+z)/2,z]:
  rod((66,y,-7),(66,y,-5.7),.055,gold,10);box(66,y,-6.93,.3,.26,.2,graph)
 for h in [-6.36,-5.7]:rod((66,a,h),(66,z,h),.053,alu,10)
end('机务   /   打开的工具车和软线',.011,bay)
# localized residual vapour
mist=b.data.materials.new('微量散射');mist.use_nodes=True;t=mist.node_tree;t.nodes.remove(t.nodes.get('Principled BSDF'));u=t.nodes.new('ShaderNodeVolumeScatter');u.inputs[1].default_value=.0023;u.inputs[0].default_value=(.64,.76,1,1);t.links.new(u.outputs[0],t.nodes.get('Material Output').inputs['Volume'])
box(57,40,-1,17,38,13,mist,1.5);o=end('气闸   /   泄压薄雾',0,lum);o.display_type='WIRE'
