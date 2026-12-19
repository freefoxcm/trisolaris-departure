# Narrow the original access ladder and replace its oversized tread intervals.
co=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',co);co=co.reshape(-1,3)
X,Y,Z=co.T
for yy in [-102,-74, -18,11,94]:
 mask=((X>=224.01)&(X<=224.49)&(abs(Y-yy)<1.08)&(Z>=1.79)&(Z<=12.47))
 if yy!=-102:continue
 Y[mask]=yy+.394*(Y[mask]-yy)
for yy in [-74.75,-64.75]:
 mask=(X>=235.2)&(X<=236.8)&(abs(Y-yy)<.269)&(Z>=-2.84)&(Z<=-1.96)
 X[mask]=236+.38*(X[mask]-236)
 Y[mask]=yy+.65*(Y[mask]-yy)
 Z[mask]=-2.4+.55*(Z[mask]+2.4)
m.vertices.foreach_set('co',co.ravel());m.update()
for yy in [-74.75,-64.75]:
 box(235.68,yy,-2.8,1.55,1.35,.46,iron,.27)
 line((235.2,yy,-2.4),(236.11,yy,-2.4),.589,ash,24)
 line((236.06,yy,-2.4),(236.42,yy,-2.4),.477,iron,32)
 line((236.42,yy,-2.4),(236.501,yy,-2.4),.396,al,32)
 line((236.5,yy,-2.4),(236.56,yy,-2.4),.351,rub,32)
 line((236.55,yy,-2.4),(236.61,yy,-2.4),.234,5,32,.187)
 for i in range(6):
  dy=.44*cos(i*pi/3);dz=.44*sin(i*pi/3)
  line((236.39,yy+dy,-2.4+dz),(236.55,yy+dy,-2.4+dz),.044,al,6)
 box(236.1,yy,-1.89,1.23,1.11,.12,ash,.09)
 for dx in [-.23,.23]:line((236.63,yy+dx,-2.78),(236.63,yy+dx,-2.02),.034,iron,8)
 pipe([(235.32,yy,-2.39),(234.39,yy,-2.54),(234.31,yy,-3.45),(235.13,yy-.35,-4.14),(235.51,yy-.35,-9.87)],.114,iron)
 y=yy+.74
 box(236.37,y,-6.42,.38,1.91,6.2,iron,.15)
 box(236.58,y,-6.33,.27,1.59,5.78,fog,.13)
 box(236.76,y,-6.67,.14,1.34,3.69,ash,.07)
 for j in range(10):
  box(236.854,y,-8.07+j*.23,.133,1.04,.108,iron,.034)
 for z in [-9.2,-4.1,-4.7,-8.47]:
  box(236.74,y,z,.37,2.21,.28,al,.081)
  for dy in [-.86,.86]:line((236.88,y+dy,z),(237.04,y+dy,z),.106,iron,6)
 for sg in (-1,1):
  strut((236.57,y+sg*1.38,-9.89),(236.57,y+sg*.8,-8.39),.41,.46,ash,.07)
  line((236.54,y+sg*.88,-8.61),(236.54,y+sg*.88,-4.05),.11,cu if sg<0 else al)
 area('航标反光',(236.85,yy,-2.42),(236.83,yy+.32,-4.74),.45,.45,32,(1,.129,.01))
for j in range(8):
 y=-76.8+j*2.06
 box(237,y,-9.715,4.67,1.98,.18,ash if j not in [2,5] else fog,.062)
 for x in [235.51,238.8]:
  for a in [-.71,.71]:bolt(x,y+a,-9.636,.091)
 box(239.42,y,-10.43,.26,1.89,1.24,iron,.1)
 box(239.56,y,-10.36,.12,1.66,.85,C([ash,fog,ash]),.051)
 box(239.63,y,-10.18,.06,1.12,.093,och)
rails(V((239,-77)),V((239,-61)),-9.6,al)
for i in range(30):
 if i%3:line((224.37,-102.422,2.15+i/3),(224.37,-101.58,2.15+i/3),.058,al,10)
for sg in [-1,1]:
 y=-102+sg*.41
 line((224.38,y,1.75),(224.38,y,13.7),.074,och,12)
 for z in [2.14,5.15,8.15,11.13,12.61]:
  box(223.99,y,z,1.05,.171,.235,ash,.072)
  line((224.47,y,z),(224.56,y,z),.091,al,6)
box(223.11,-102,12.29,2.43,2.6,.27,fog,.17)
box(223.11,-102,1.93,2.43,2.6,.36,iron,.15)
# Stepped bracket surrounding the worklight and opened cart with tools
for yy in [-106,-99,-95]:
 box(225,yy,10.32,1.3,2.41,.51,iron,.19)
 box(225,yy,10.02,1.15,2.05,.18,ice,.06)
 line((225,yy,10.5),(225,yy,15.1),.167,ash)
for j in range(9):
 box(225.18,-98.55+j*.79,6.32,.71,.62,1.87,ash,.13)
 box(225.59,-98.55+j*.79,6.47,.22,.5,1.17,iron,.06)
for yy in [-87,-84]:
 line((226.1,yy,5.97),(226.1,yy,7.24),.16,iron)
strut((225,-88,6.53),(225.44,-83,7.67),.32,3.1,och,.07)
for j in range(7):line((226.44,-87.8+j*.59,6.21),(226.44,-87.8+j*.59,6.78+U(0,.28)),.113,al,8)
g.end('夜班 / 舷灯、爬梯、工装平台',.028)
# Plating of large unbroken side faces
for sg in (-1,1):
 for i,(a,e) in enumerate([(-29,-9),(-8,24),(25,78),(79,115),(116,158)]):
  x=sg*(93 if i<2 else 98);z=[47,53,57,58,58][i]
  beam([(a,x,z-5,8,10,2.5),(a+4,x,z,11,14,3),(e-2,x,z,11,14,3),(e,x,z-1,10,12,3)],ash if i!=1 else fog)
  yy=(a+e)/2
  box(x+sg*5.5,yy,z,.47,e-a-8,7.8,iron,.18)
  for j in range(int((e-a-10)/2.38)):
   y=a+6+2.38*j
   strut((x+sg*5.95,y,z-3.2),(x+sg*5.95,y+1.1,z+3.2),.68,1.06,ash if j%5 else fog,.2)
  for y in [a+5,e-4]:
   box(x,y,z+7,8,1.81,1.02,fog,.41)
   for dx in [-2.7,2.7]:bolt(x+dx,y,z+7.57,.21)
  if i==2 and sg==1:
   box(x,yy,64.73,7.8,23,1.84,iron,.93)
   for j in range(9):box(x,yy-9+j*2.2,65.7,6.81,1.17,.75,al,.19)
for k in [cu,al]:
 for n in M[k].node_tree.nodes:
  if n.type=='MAP_RANGE':
   n.inputs[3].default_value+=.134;n.inputs[4].default_value+=.09
patina=pmat('氧化覆层',(.099,.086,.065),.61,.54,.74)
for i in range(-2,3):
 x=i*10.8;z=50.2-1.3*abs(i);radius=3.92 if i!=0 else 5.16
 for y in [14,24,32,49,57,72,81,89]:
  l=U(.64,2.86)
  line((x,y,z),(x,y+l,z),radius+.065,C([patina,iron,patina,ash]),32)
  line((x,y+l,z),(x,y+l+.34,z),radius+.18,al,32)
 for y in ([36,62] if i in (-1,2) else [16,69]):
  line((x,y,z),(x,y+U(4,11),z),radius+.14,ash if i!=1 else patina,32)
# Mechanical header set into the rear of the raised fairing
box(0,113,58,65,19,21,iron,3.3)
box(0,114,68.3,66,22,5,ash,3)
for i in range(-2,3):
 x=i*10.8
 line((x,99,55),(x,108,57),5.21,iron,24,5.32)
 line((x,99,55),(x,100.3,55.22),5.58,fog,32)
 box(x,112,70.89,10.3,14,1.53,fog if i!=0 else ash,1.2)
 for j in range(6):box(x,108+j*1.51,71.74,8,.78,.32,iron,.23)
for x in [-17,17]:
 box(x,126,72,24,14,5.4,ash,2.1)
 for u in [-1,1]:box(x+u*5.46,125,74.76,10.56,8.74,1.52,iron,.75)
g.end('管井 / 氧化、法兰及后端汇流座',.074)
# Closed volume of fine suspended condensate local to the bay, no vacuum fog.
vol=b.data.materials.new('泊位 / 冷凝微粒');vol.use_nodes=True;nt=vol.node_tree;n=nt.nodes;l=nt.links.new
pv=n.new('ShaderNodeVolumeScatter');pv.inputs['Color'].default_value=(.78,.83,.91,1);pv.inputs['Anisotropy'].default_value=.23
uv=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeVectorMath');sep.operation='DISTANCE';sep.inputs[1].default_value=(.5,.5,.5);l(uv.outputs['Generated'],sep.inputs[0])
noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=4.7;noise.inputs['Detail'].default_value=4;l(uv.outputs['Generated'],noise.inputs[0])
att=n.new('ShaderNodeMapRange');att.inputs[1].default_value=.12;att.inputs[2].default_value=.5;att.inputs[3].default_value=.021;att.inputs[4].default_value=0;l(sep.outputs[1],att.inputs[0])
mix=n.new('ShaderNodeMath');mix.operation='MULTIPLY';l(noise.outputs[0],mix.inputs[0]);l(att.outputs[0],mix.inputs[1]);l(mix.outputs[0],pv.inputs['Density'])
outlet=n.get('Material Output')
for j in list(outlet.inputs[0].links):nt.links.remove(j)
l(pv.outputs[0],outlet.inputs['Volume'])
M.append(vol);box(219,-92,6,29,39,16,len(M)-1);mist=g.end('泊位 / 微量冷凝雾',0);mist.display_type='WIRE'
