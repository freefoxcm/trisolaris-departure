# heat shield, inner nozzle liners and three separate pressure-bounded volumes
def gas(label,x,y,z,w,h,reach,strength):
 if rev>=6:
  strength*=.17 if x else .12
  reach*=.935
  h*=.91 if x else .95
  w*=.91
 if rev>=7:
  strength*=.51 if x else .72
  h*=.84 if x else .73
  y-=4.4 if x else 3.4
 m=b.data.materials.new('VS  /  '+label);m.use_nodes=True;t=m.node_tree;t.nodes.clear();L=t.links.new
 def node(kind,x,y):
  n=t.nodes.new('ShaderNode'+kind);n.location=(x,y);return n
 def link(a,p):
  if isinstance(a,(float,int,tuple)):p.default_value=a
  else:L(a,p)
 def vm(op,a,c,i,j):
  u=node('VectorMath',i,j);u.operation=op;link(a,u.inputs[0]);link(c,u.inputs[1]);return u.outputs[0]
 def math1(op,a,c,i,j):
  u=node('Math',i,j);u.operation=op;link(a,u.inputs[0]);link(c,u.inputs[1]);return u.outputs[0]
 def remap(a,lo,hi,st,en,i,j):
  u=node('MapRange',i,j);u.interpolation_type='SMOOTHERSTEP';u.clamp=True
  for k,v in enumerate([a,lo,hi,st,en]):link(v,u.inputs[k])
  return u.outputs[0]
 p=node('TexCoord',-2060,50).outputs['Object']
 v=vm('SUBTRACT',p,(x,y,z),-1850,0);axis=vm('MULTIPLY',v,(1/w,-1/reach,1/h),-1650,25)
 no=node('TexNoise',-1420,-300);L(vm('MULTIPLY',v,(.56,.065,.56),-1690,-280),no.inputs[0]);no.inputs['Scale'].default_value=1;no.inputs['Detail'].default_value=4;no.inputs['Roughness'].default_value=.66
 jitter=vm('MULTIPLY',vm('SUBTRACT',no.outputs[1],(.5,.5,.5),-1190,-355),(.29,.24,.34),-982,-352)
 sep=node('SeparateXYZ',-741,198);L(vm('ADD',axis,jitter,-951,185),sep.inputs[0]);r,u,k=sep.outputs
 def exp2(a,i,j):return math1('MULTIPLY',a,a,i,j)
 xx=exp2(r,-569,432)
 if x==0:xx=exp2(xx,-368,495)
 radius=math1('ADD',xx,exp2(k,-560,220),-151,373)
 shade=math1('MULTIPLY',remap(radius,0,1,1,0,64,440),remap(u,0,1,1,0,-380,-42),279,314)
 fade=math1('MULTIPLY',shade,remap(no.outputs[0],.28,.67,.34,1.27,70,-32),480,255)
 n=node('VolumePrincipled',1132,468);out=node('OutputMaterial',1460,437)
 color=node('ValToRGB',744,138);el=color.color_ramp.elements;el[0].position=.03;el[0].color=(.044,.177,.493,1);el[1].position=.94;el[1].color=(.525,.795,.965,1)
 a0=el.new(.475);a0.color=(.093,.361,.683,1);L(shade,color.inputs[0]);L(color.outputs[0],n.inputs['Emission Color'])
 n.inputs['Color'].default_value=(.2,.39,.61,1)
 L(math1('MULTIPLY',.025,fade,790,523),n.inputs['Density']);L(math1('MULTIPLY',fade,strength,774,-130),n.inputs['Emission Strength'])
 L(n.outputs[0],out.inputs['Volume'])
 box(x,y-reach*.54,z,2.44*w,1.15*reach,2.51*h,m,.45);o=end(label,0,lum);o.display_type='WIRE'
def sector(q,t0,t1,profile,m):
 arr=[]
 for i in range(5):
  t=t0+(t1-t0)*i/4
  arr.append([q-Y*a+(X*cos(t)+Z*sin(t))*r for a,r in profile])
 loft(arr,m)
for sg in (-1,1):
 p=V((sg*50,-286,0))
 lumcore=flare('低温内壁'+str(sg),(.087,.321,.536),.86 if sg>0 else .63)
 rod(p+Y*22,p-Y*2,23.1,graph,80,17.6)
 for profile,m in [
  ([(-15,24.76),(-3,23.7),(2.3,22.9),(5,20.7),(3.7,17),(-15,16)],iron),
  ([(-9,24.48),(-7,24.36),(-6.3,24.8),(-7,25.1),(-9,25.1)],brass),
  ([(-2,23.1),(-1,24.4),(.82,24.07),(2,22.1),(.2,20)],slate),
  ([(0,21.31),(11,20.91),(17,20.3),(18,19.3),(17,16.82),(6,14.33),(-1,13.8)],soot),
  ([(6,22.1),(8.62,22),(9.1,20.1),(5.8,20.3)],brass),
  ([(11,20.8),(12.62,20.64),(13.62,19.1),(10,18.42)],iron),
  ([(16.54,20.37),(18.5,20.84),(19.22,19.14),(19.18,16.14),(15,15.33),(14.41,16.03)],graph),
  ([(1,15),(4,14.72),(6,12.77),(2,11.5)],brass),
  ([(2,12),(3,11),(2.3,7.8),(1,8)],lumcore)]:
  roundel(p,-Y,profile,m,96)
 rod(p-Y*1.78,p-Y*3.1,10.53,lumcore,80,10)
 for i in range(32):
  a=tau*i/32;t=a+.5*tau/32;dir=X*cos(t)+Z*sin(t);v=X*sin(t)-Z*cos(t)
  q=p+dir*21
  sector(p,a+.006,a+.19,[(1,22),(4,22.46),(6,21.74),(6,20),(0,20)],C([graph,slate,iron,brass]))
  sector(p,a+.005,a+.191,[(9.1,21.32),(16.9,20.3),(18.42,18.52),(16,18.1),(8.8,20.3)],C([brass,graph,ink,slate,graph]))
  sector(p,a+.004,a+.193,[(5,14),(14,15.2),(19.28,16.42),(19.54,15.91),(17,15.01),(5,12.31)],C([iron,brass,slate,graph,bronze]))
  rod(q-Y*.71+dir*1.68,q-Y*14.3-dir*.42,.44,slate,10)
  if i%4==0:
   rim(q-Y*2+dir*1.05,v*3.18,dir*2.57,-Y*10-dir*1.13,graph,.67)
   rod(q+dir*3-Y*3,q+dir*1.66-Y*9,.39,brass,12)
  for u in (-.72,.72):
   a1=p+dir*18.52+v*u-Y*19.08;rod(a1,a1-Y*.36,.207,alu,8)
 for i in range(6):
  t=tau*(i+.27)/6;dir=X*cos(t)+Z*sin(t)
  light('内衬反光',p+dir*8.2-Y*10,p+dir*17-Y*14,U(370,1290),(.158,.381,.624),6.8,3.3)
 for i in range(8):
  a=i*tau/8
  sector(p,a+.046,a+.72,[(-8,24.4),(0,23.7),(1,22.2),(-4,21.6),(-12,23.4)],C([graph,slate,ash,slate]))
 end(('右' if sg>0 else '左')+'   /   分瓣热衬与承载环',.061,rear)
 gas(('右' if sg>0 else '左')+'   /   渐消气流',sg*50,-288,0,14.47,14.47,40 if sg==1 else 36,.286 if sg==1 else .214)
# broad bevels encasing one lateral aperture
def collar(pro,m):
 loft([[(x,-y,z-2.1) for x,z in rect(w,h,c)] for y,w,h,c in pro],m,True)
collar([(266,62,43,7.9),(280,60,39,7.3),(293,56.1,29,5.8),(299,50,25,5),(300,45,16,3.2),(285,40,11,3),(266,41,12,3)],iron)
collar([(290,56.2,29.6,6.2),(295,56.6,28.1,5.1),(296,54.2,25.1,3.2),(290,52,24.9,4.5)],slate)
collar([(295,53,26,5),(304,52,19.4,4),(307,50,17.6,3.1),(307,47.7,13.4,2.92),(297,44,11.87,2.1),(294,46,14,2.7)],soot)
collar([(304.8,52,19.7,4.1),(307.8,51.3,18.3,3.1),(307.8,48.6,14.1,3.12),(306.8,47,13.5,3),(305,48,16,3)],brass)
collar([(287,45,13,2.41),(304,48,14.1,3),(304,46,12.6,2.34),(293,43,8.7,1.3),(287,41,9,1.68)],graph)
hull([(-290,0,-2.1,46,12,3),(-281,0,-2.1,46,15,4)],ink)
hull([(-291.6,0,-2.1,40,6,1.43),(-290,0,-2.1,39,7.1,1.9)],flare('缝隙余光',(.15,.45,.62),.17))
for sg in (-1,1):
 hull([(-299,0,-2.1+sg*11.6,47,1.42,.49),(-284,0,-2.1+sg*16.6,56,6,2.21),(-270,0,-2.1+sg*17.9,54,9,2.42)],slate if sg==1 else graph)
 for x,w in [(-19.46,7.15),(-9.41,12.27),(.45,6.7),(9.72,11.1),(19.63,7.74)]:
  hull([(-305.2,x,-2.1+sg*9.61,w-.84,1.1,.34),(-296,x,-2.1+sg*13.15,w,3.48,.76),(-287,x,-2.1+sg*17,w,3.55,.91)],C([slate,graph,iron,brass]))
  for a in [-1,1]:
   p=V((x+a*(w/2-.85),-303,-2.1+10.7*sg))
   rod(p,p+.57*sg*Z,.24,alu,8)
 for i in range(26):
  x=-20.6+i*1.64
  strut((x,-293,-2.1+sg*4.21),(x,-305,-2.1+sg*6.48),1.51,.69,C([slate,brass,graph,iron]),.11)
 for i in [-1,0,1]:
  light('狭口反射',(i*13,-298,-2.1),(i*13,-303,-2.1+sg*6.64),U(230,510),(.21,.52,.91),9,1.4)
 for j in range(4):
  x=sg*(13+j*2.66);tube([(x,-275,15),(x,-280,20),(x,-286,18),(x,-295,12)],.71,brass if j==2 else iron,14)
 hull([(-293,sg*26.22,1,6,18,2),(-285,sg*27.66,2,7,31,3),(-269,sg*28,4,9,38,3.2)],graph)
 for j in range(5):
  box(26.41*sg,-293,6.6-j*3.6,3.6,1.8,2.51,slate,.44)
  box(26.41*sg,-294,6.6-j*3.6,1.93,.54,.89,ink,.126)
end('中央扁口   /   内凹单腔和隔热唇',.072,rear)
gas('中央扁口   /   薄层气流',0,-291,-2.1,22.6,5.42,31,.183)
