# Interlocked roots, side fairings and inset nose deck
random.seed(183)
for sg in (-1,1):
 def ledge(a,m):hull([(y,sg*x,z,w,h,c) for y,x,z,w,h,c in a],m)
 ledge([(29,19,21,17,14,3),(51,23,26,24,14,4),(67,26,28,28,17,6),(91,29,29,28,15,4.6),(135,25,26,26,13,3.3),(167,22,24,23,11,3),(207,19,21,18,10,3),(237,16,18,15,9,2),(279,11,12,10,7,2)],graph)
 ledge([(47,24,26,16,9,2.5),(69,31,29,21,11,3.2),(85,37,29,11,12,3),(98,38,28,11,9,3),(104,37,27,8,7,1.7)],ash)
 ledge([(92,39,27,9,8,2),(110,38,27,12,9,3.1),(127,33,25,11,10,3.1),(154,30,24,10,8,2.4),(191,26,22,9,6,2.1),(202,25,21,5,4,1.4)],graph)
 ledge([(123,35,26,6,7,1.5),(146,32,26,10,9,2.7),(176,28,24,9,8,2),(211,24,21,7,7,2),(237,21,18,4.6,4.6,1.3)],ash)
 ledge([(207,23,19,6,7,1.2),(237,21,18,10,7,2),(258,16,16,12,8,2),(272,13,15,9,7,2),(283,11,12,7,4,1.2)],slate)
 ledge([(224,20,19,4,4,1.2),(240,21,19,9,6,2),(253,18,18,10,6,1.4),(274,16,14,7,5,1.5),(284,14,12,5,4,1.3)],ceramic)
 for table in [[(73,35,34),(89,39,32),(116,36,30),(144,31,29)],[(148,32,29),(174,28,27),(200,25,24),(229,21,21)],[(213,21,21),(240,19,21),(258,16,20),(272,13,17)]]:
  for i in range(2):
   pts=[(sg*(x+.86*i),y,z-.26*i) for y,x,z in table]
   tube(pts,.38,brass if i else iron,12)
   for u,v in zip(pts,pts[1:]):
    for t in [.23,.71]:
     p=V(u).lerp(V(v),t);rod(p-Y*.39,p+Y*.39,.59,slate,10)
     if i==1:box(p.x,p.y,p.z-1,.63,.67,2.71,iron,.11)
 for i,(y,x,z,h) in enumerate([(53,21,31,5),(73,30,33,4.5),(80,30,32,5),(103,31,30,4.6),(107,31,30,4.8),(132,29,27,4.5),(160,25,26,3.1),(185,23,24,3),(221,18.6,21,3),(237,17,19,2.9),(266,12.5,16,2.6)]):
  w=U(1.65,3.32);m=C([slate,graph,iron,ash])
  a=V((sg*(x-3),y,z+h));p=V((sg*(x+3),y+3,z-2.7));q=V((sg*(x+7),y+6,top(y+6,x).z-.55))
  strut(a,p,w,2.21,m,.37);strut(p,q,w,1.79,m,.38)
  if i in (2,5,7,8):
   rod(a+Z*.41,a+Z*1.17,.68,brass,16)
 for y in [246,261,277,285]:
  xc,z,w,h,c=station(y)
  x=xc+1.2
  if y==246:continue
  plate(x,y,4.9 if y<280 else 3.86,1.8,.26,slate,.35,.67)
  plate(x,y,3.36,1.15,.27,iron,.24,.87)
  latch(x,y,1.21)
 # Forward cheek plates with nested center relief
 strip(4,265.41,282.7,.042,.373,.04,.42,slate,.935,.56,1.2,-1.6)
 strip(4,266.36,281.86,.072,.34,.08,.383,ash,1.09,.911,1.2,-1.56)
 strip(4,283,287,.046,.394,.052,.368,graph,.94,.53,-1.63,-1.26)
 for i in range(5):
  strip(4,272.55+i*1.21,273.27+i*1.21,.093,.27,.091,.266,ink,1.17,1.03,.76,.75)
 for y,t in [(248,257),(276,288),(288.31,298)]:
  strip(3,y,t,.035,.96,.042,.97,graph,.76,.39)
  strip(3,y+.66,t-.61,.09,.86,.14,.84,ceramic,.94,.66)
  strip(3,y+1.25,y+2.46,.18,.76,.18,.76,iron,1.04,.85)
 for y in [90,134,221,262]:
  for t in [0,1]:
   p=V((sg*(6.21-(y-90)*.021),y+1.64*t,15.8-(y-90)*.023))
   box(p.x,p.y,p.z-1,2.56,.81,3.1,slate,.074)
 # Bridge the final exposed copper rail
 ledge([(249,7.2,11,5,5,1.2),(260,7,13,6,9,1.7),(281,5.23,10,5,9,1.66),(291,4,7,5,6,1.5),(299,2.69,4.5,4,4,1)],graph)
 for y,z,x in [(264,16,6),(277,14,5.5),(289,10,4.3),(297,6.8,3.6)]:
  box(sg*x,y,z-.64,4,2.62,2.44,iron,.54)
  box(sg*x,y,z+.53,2.76,1.76,.57,brass,.32)
 end(('右' if sg>0 else '左')+'   /   连体根罩与前缘防护板',.055,fore)
# create nonuniform hot core in deep recesses, using local position gradients
def coremat(name,x,y,z,rad,scale,pwr):
 m=b.data.materials.new('VS   /   '+name);m.use_nodes=True;t=m.node_tree;t.nodes.clear();L=t.links.new
 def node(n,x,y):
  u=t.nodes.new('ShaderNode'+n);u.location=(x,y);return u
 def mathf(op,a,b1,x,y):
  n=node('Math',x,y);n.operation=op;L(a,n.inputs[0])
  if type(b1) in (int,float):n.inputs[1].default_value=b1
  else:L(b1,n.inputs[1])
  return n.outputs[0]
 n=node('VectorMath',-1400,80);n.operation='SUBTRACT';L(node('TexCoord',-1620,100).outputs['Object'],n.inputs[0]);n.inputs[1].default_value=(x,y,z)
 q=node('VectorMath',-1150,90);q.operation='MULTIPLY';L(n.outputs[0],q.inputs[0]);q.inputs[1].default_value=scale
 r=node('VectorMath',-889,64);r.operation='LENGTH';L(q.outputs[0],r.inputs[0])
 a=node('TexNoise',-1140,-191);a.inputs['Scale'].default_value=1.78 if rev>=8 else .66;a.inputs['Detail'].default_value=6;a.inputs['Roughness'].default_value=.67;L(n.outputs[0],a.inputs[0])
 lum=mathf('ADD',mathf('MULTIPLY',r.outputs['Value'],.905/rad,-667,91),mathf('MULTIPLY',a.outputs[0],(.143 if rev>=8 else .46),-699,-200),-428,54)
 col=node('ValToRGB',-170,128);L(lum,col.inputs[0]);e=col.color_ramp.elements
 e[0].position=.27;e[0].color=(.705,.901,1,1);e[1].position=.99;e[1].color=(.0005,.002,.006,1)
 for i,c in [(.51,(.213,.536,.769)),(.66,(.018,.111,.253)),(.84,(.002,.014,.051))]:
  v=e.new(i);v.color=(*c,1)
 emit=node('Emission',225,114);L(col.outputs[0],emit.inputs[0]);emit.inputs[1].default_value=pwr
 L(emit.outputs[0],node('OutputMaterial',484,95).inputs[0]);m.cycles.emission_sampling='NONE';return m
for sg in [-1,1]:
 x=sg*50;p=V((x,-286,0))
 energy=coremat('深层离子核 '+str(sg),x+.56*sg,-292,.34,(7.47 if sg>0 else 6.33) if rev>=8 else 8.8,(1,.06,.95),((4.5 if sg==1 else 3.5) if rev>=8 else (9.7 if sg>0 else 6.9)))
 rod(p-Y*5.66,p-Y*6.36,7.96,energy,80,7.89)
 roundel(p,-Y,[(5.32,9.88),(6.92,8.55),(6.87,7.21),(6.2,7.51),(5.39,7.67)],soot,72)
 for i in range(9):
  t=i*tau/9
  sector(p,t+.08,t+U(.45,.61),[(4.86,11.3),(6.82,9.6),(7.16,8.65),(6.48,8.21),(5.8,9.18)],C([graph,iron,brass]))
 light('内腔泛射',p-Y*7.14,p-Y*16,1250,(.19,.48,.94),9)
 for j in range(4):
  v=X*cos(j*pi*.5+.32)+Z*sin(j*pi*.5+.32)
  light('高温反射',p+v*4-Y*9.34,p+v*11-Y*7.2,U(195,579),(.27,.52,1),4.85,2.18)
# central slit is a single recessed, contoured aperture
em=coremat('狭口深层辉光',-1.66,-294.16,-2.45,3.67,(.142,.02,1.2),.18 if rev>=8 else 6.2)
hull([(-294.43,0,-2.1,40,6.72,1.11),(-293.1,0,-2.1,42,7,1.5)],em)
for sg in (-1,1):
 for j in range(11):
  x=-17.96+j*3.53
  h=U(1.29,2.56)
  rim(V((x,-296.3,-2.1+sg*(2.1+.54*h))),X*3.39,Z*h,Y*2.29,iron,.23)
  if j%3==1:box(x,-296.35,-2.1+sg*2.77,2.26,.28,.66,brass,.075)
 for x in [-11,3.8,12.33]:
  light('狭缝热反射',(x,-295.71,-2.25),(x,-301,-2.1+sg*5.87),U(150,480),(.132,.43,.91),5.7,1.4)
end('尾舱   /   暗部隔环和深腔辉光',.041,rear)
