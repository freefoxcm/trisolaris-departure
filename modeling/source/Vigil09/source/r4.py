# gradient of heat loss between cells
for o in lum.objects:
 if o.name.startswith('尾缘反照'):o.data.energy*=.107
 if o.name.startswith('离子反射'):o.data.energy*=.35
 if o.name.startswith('折回光'):o.data.energy*=.37
cyan.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=2.15
for i,(x,y,z,r) in enumerate([(50,-287,0,21),(-50,-287,0,21),(15,-286,-10,11.7),(-15,-286,-10,11.7),(0,-292,10,8.2)]):
 p=V((x,y,z));f=[.92,.69,.29,.21,.11][i]
 for j in range(24 if i<2 else 12):
  u=X*cos(j*tau/(24 if i<2 else 12))+Z*sin(j*tau/(24 if i<2 else 12));v=u.cross(Y)
  a=p-Y*r*.794+u*r*.806
  h=U(.04,.127)*r
  rim(a,u*r*.19,v*r*(.188 if i<2 else .401),-Y*h,C([ink,graph,slate,graph]),r*.024)
  if j%4!=1:rod(a+u*.036*r-Y*h,a+u*.036*r-Y*h*1.2,r*.021,alu,8)
 if i<2:
  roundel(p,-Y,[(.29*r,.71*r),(.685*r,.668*r),(.648*r,.604*r),(.32*r,.58*r)],graph,64)
  roundel(p,-Y,[(.49*r,.622*r),(.524*r,.622*r),(.522*r,.603*r),(.467*r,.601*r)],bronze,64)
 # luminous diffusive gas only in hot part of each bell
 m=b.data.materials.new('稀薄电离气体 '+str(i+1));m.use_nodes=True;t=m.node_tree;t.nodes.remove(t.nodes.get('Principled BSDF'))
 n=t.nodes.new('ShaderNodeVolumePrincipled');n.inputs['Density'].default_value=.11;n.inputs['Color'].default_value=(.26,.47,.72,1);n.inputs['Emission Color'].default_value=(.227,.522,.94,1);n.inputs['Emission Strength'].default_value=f*1.27
 t.links.new(n.outputs[0],t.nodes.get('Material Output').inputs['Volume'])
 rod(p-Y*r*.105,p-Y*r*.61,r*.594,m,48,r*(.586 if i<2 else .453))
 o=end('推进室   /   腔内散射 '+str(i+1),0,lum);o.display_type='WIRE'
# Detail sunlit stern apron from actual surveyed spine stations
def aftZ(y):
 if y<-227:return 30.5+(y+276)*15.5/49
 return 46+(y+227)*4.5/48
def route(p,q,r,m):
 rod(p,q,r,m,12);d=(V(q)-V(p)).normalized()
 for t in [.05,.53,.93]:
  a=V(p).lerp(V(q),t);rod(a-d*.23,a+d*.23,1.36*r,slate,12)
for sg in [-1,1]:
 for j in range(3):
  x=sg*(6.1+j*2.08)
  for y,t in [(-271,-247),(-247,-227),(-227,-209)]:
   route((x,y,aftZ(y)+1.75),(x,t,aftZ(t)+1.75),.83 if j!=1 else .63,[slate,bronze,alu][j])
 for i,(y,w,l) in enumerate([(-258,3.4,9),(-244,5,13),(-229,7,8),(-217,5,10)]):
  x=sg*(12+i*1.86)
  p=V((x,y-l*.5,aftZ(y-l*.5)));q=V((x,y+l*.5,aftZ(y+l*.5)))
  strut(p,q,w,4.6,graph,.7);strut(p+Z*2.22,q+Z*2.22,w*.85,.59,slate,.21)
  for j in range(5):
   a=p.lerp(q,.15+.166*j);box(a.x,a.y,a.z+2.66,w*.69,.6,.32,C([graph,alu,slate]),.076)
 for j in range(4):
  y=-264+14.37*j;p=V((sg*4.2,y,aftZ(y)+2.88))
  strut(p,p+X*sg*7.5,.93,.84,ash,.17)
  for x in [4.2,11.7]:box(sg*x,y,p.z-1.81,1.13,1.17,4.66,graph,.19)
for y in [-266,-231,-216]:
 box(0,y,aftZ(y)+.46,6.7,5.8,2.2,slate,.85)
 for x in [-2.3,2.3]:box(x,y,aftZ(y)+1.87,.68,4,.43,bronze,.18)
for sg in (-1,1):
 for i in range(2):
  x=sg*(22+3*i)
  tube([(x,-226,39),(x,-214,47),(x,-199,51),(x,-186,51),(x,-182,44)],.77,graph if i else alu,14)
end('后部配管   /   鞍座与双联排气廊',.058,eq)
# bridge walkways, recessed observation pods, antennas
for j,(z,w,l,y,c) in enumerate([(56.84,63,105,-144,12),(65.84,49,78,-136,9),(74.84,42,58,-126,10),(80.84,48,45,-120,8)]):
 back=y-l*.5
 box(0,back+.75,z-.32,w-c*2+.52,3.42,1.54,graph,.37)
 for x in range(-int(w/2-c-1),int(w/2-c),3):
  box(x,back-.91,z-.29,2.76,.55,1.02,C([slate,graph,ash]),.09)
  if x%4:box(x,back-1.22,z-.18,1.81,.21,.33,C([W[1],W[0],glass,W[3]]))
 for x in [-1,1]:
  xx=x*(w/2-.78);a=back+c;f=y+l/2-c
  for k in range(ceil((f-a)/4)):
   yy=a+k*4
   box(xx,yy,z-.17,2.64,3.68,1.42,C([slate,graph,slate]),.41)
   if k%5<3:
    box(xx+1.26*x,yy,z-.29,.43,2.86,.84,ink,.13)
    box(xx+1.5*x,yy,z-.24,.09,2.39,.4,C([W[0],W[2],glass,W[3]]))
   if k%6==0:box(xx,yy,z+.78,2.16,2.46,.85,ash,.26)
   rod((xx,yy,z+.26),(xx,yy,z+1.59),.089,slate,8)
  rod((xx,a,z+1.52),(xx,f,z+1.52),.108,alu,10)
  box(x*(w/2-c-2.1),back+5,z+1.2,3.9,8.48,3.33,graph,.87)
  for k in range(4):
   box(x*(w/2-c-2.1),back+3+k*1.34,z+2.91,3,.7,.37,slate,.14)
  if j in [0,1,3]:
   a=V((x*(w/2-c-2.1),back+2.3,z+2.82))
   rod(a,a+Z*(4+j),.26,slate,10,.11)
   rod(a+Z*(4+j),a+Z*(4.5+j),.14,nav,8)
  for dx in [0,2.24]:
   a=V((x*(w/2-c-6.75-dx),back+1,z+.73))
   tube([a-Z*1.44,a+Y*2,a+Y*8,a+Y*9-Z*1.77],.38,bronze if dx==0 else alu)
 for k in range(5):
  xx=k*2.22-4.44
  box(xx,back+3.7,z+.45,2,5.6,1.3,ink,.26)
  for h in range(4):box(xx,back+2+h*.94,z+1.16,1.66,.51,.33,slate,.1)
end('指挥塔   /   观测舱、天线与检修栈桥',.035,hab)
