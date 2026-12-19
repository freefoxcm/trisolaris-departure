# Distinct materials selected using physical regions of the original hull.
def addmat(k):
 m.materials.append(M[k]);return len(m.materials)-1
kash=addmat(ash);kfog=addmat(fog);kiron=addmat(iron)
for p in m.polygons:
 if p.material_index not in [13,8,1,0]:continue
 x,y,z=p.center
 if p.material_index==13 and y<216 and abs(x)<164:p.material_index=kash
 elif p.material_index==8 and 104<abs(x)<161 and -40<y<157 and z>34:p.material_index=kfog
 elif p.material_index==8 and y>820 and z<-19:p.material_index=kiron
 elif abs(x)>100 and abs(x)<163 and y<220 and abs(z)<26 and p.area>600:p.material_index=kiron
m.update()
# Vary ventral recesses, transition between gallery and foredeck
for name in ['舰腹 / 分层廊道、承力梁和底舱','分离舱 / 右舷 · 外壳与底龙骨','分离舱 / 左舷 · 外壳与底龙骨']:
 me=s.objects[name].data;arr=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',arr);arr=arr.reshape(-1,3);xx,yy,zz=arr.T
 bot=zz<-33
 if name.startswith('舰腹'):
  yy[bot]+=np.sin(yy[bot]*.046+np.sign(xx[bot])*1.27)*5
  zz[bot]+=2.1*np.sin(yy[bot]*.033+np.sign(xx[bot])*2)
 else:
  mask=bot&(abs(xx)<102)
  yy[mask]+=np.sin(yy[mask]*.043+np.sign(xx[mask])*1.3)*12
  zz[mask]+=np.sin(yy[mask]*.031+np.sign(xx[mask])*2)*2.2+2.71
 me.vertices.foreach_set('co',arr.ravel());me.update()
for sg in (-1,1):
 # stepped wedge to blend the bright end cap
 beam([(816,112*sg,-34,115,18,5),(873,111*sg,-33,122,22,8),(886,111*sg,-27,116,22,7),(920,111*sg,-11,110,20,6),(944,111*sg,2,99,13,5)],ash)
 for x in [82,111,140]:
  beam([(844,x*sg,-42,21,6,2),(870,x*sg,-43,23,6,2),(909,x*sg,-23,22,7,2)],fog if x==111 else iron)
 # underneath port cantilever
 for y,dy in [(-142,37),(-102,31),(-67,43),(-20,31),(16,58),(79,40),(122,55)]:
  box(137*sg,y+dy/2,0,5,dy-1,35,ash,1)
  box(134.5*sg,y+dy/2,0,1.35,dy-4,29,iron,.44)
  for z in [-13,13]:
   box(133*sg,y+dy/2,z,3.8,dy-2,3.8,fog,.74)
   box(130.96*sg,y+dy/2,z,1.2,dy-5,.96,al,.4)
  for j in range(int((dy-4)/4)):
   yy=y+4+j*4
   if j%4==2:box(133*sg,yy,1,1.82,2.31,12,ash,.4)
   else:box(133*sg,yy,1,1.12,2.8,16,iron if j%3 else fog,.28)
  strut((132*sg,y+2,-12),(132*sg,y+dy-2,13),2.5,2.38,ash,.51)
  box(132*sg,y+7,9,2.1,3.1,1.05,ice if y in [-102,16] else fog,.3)
  for sign in [-1,1]:
   strut((sg*136,y,sign*18),(sg*172,y+12,sign*32),4,6,iron,.68)
 for y in [-95,-62,-11,53,120]:
  if sg<0:
   strut((-181,y,29),(-155,y+15,50),6.9,8,ash,1.32)
   box(-159,y+14,51,42,5.41,7,fog,1)
   box(-159,y+14,55,44,7.63,1.93,iron,.63)
 for y in [-97,42]:
  area('内侧折光',(sg*117,y,4),(sg*138,y+16,0),9,4,4020,(.37,.6,1))
 for j,(x,y,z,l0) in enumerate([(74,84,-57,55),(138,273,-49,89),(73,395,-60,69),(127,522,-56,101)]):
  yy=y+sg*14
  if (j==1 and sg<0) or (j==2 and sg>0):continue
  for k in [0,1,2]:
   xx=(x-8+k*4.53)*sg
   pipe([(xx-11*sg,yy-16,z+14),(xx,yy,z-3),(xx,yy+l0*.71,z-3),(xx+8*sg,yy+l0*.88,z),(xx+27*sg,yy+l0,z+15)],1.44,al if k==2 else cu,12)
  box(x*sg,yy+6,z+2,26,16,13,iron,3)
  box(x*sg,yy+l0*.65,z+2,31,9,14,fog,2)
  for j0 in [-1,1]:
   box(x*sg+j0*9,yy+7,z-5,4,9,2,ash,.41)
 # two recessed service pockets stepped into the broad side hull
 for j,(x,y,z) in enumerate([(231,364,-45),(255,464,-43),(196,601,-53)]):
  box(x*sg,y,z+3,34,59,14,iron,7)
  box(x*sg,y,z-3,32,48,6,ash,4)
  for i in [-1,1]:
   box(x*sg+i*11,y,z-6,5,44,4,fog,1.41)
   box(x*sg+i*11,y,z-8.1,1.7,28,1,red if j==1 else iron,.52)
  for i in range(9):box(x*sg,y-15+i*3.88,z-6.8,13,2.76,2.1,iron,.32)
  box(x*sg,y+19,z-7,9,1.1,.71,warm)
g.end('反侧 / 横肋、腹部作业井和前缘收口',.13)
# Custom curved seam and maintenance pad in the sloped skin
for sg in [-1,1]:
 def slope(u,v,offset):
  a=V((117.2,-42.5,28.3)).lerp(V((158.9,28.8,36.8)),v)
  c=V((102.2,-42.5,35.7)).lerp(V((143,28.8,47.1)),v)
  return a.lerp(c,u)+V((offset*.51,-offset*.43,offset*.76))
 def tile(u0,u1,v0,v1,top,k):
  rings=[]
  for t in [-.75,top]:
   ring=[slope(u,v,t) for u,v in [(u0,v0),(u0,v1),(u1,v1),(u1,v0)]]
   for p in ring:p.x*=sg
   rings.append(ring[::sg])
  g.loft(rings,k)
 tile(-.04,1.04,.037,.972,.24,iron)
 for j,(a,e) in enumerate([(.067,.27),(.277,.62),(.627,.938)]):
  tile(.023,.64,a,e,.69,ash if j!=1 else fog);tile(.657,.984,a,e,.78,ash)
  for u in [.12,.54,.84]:
   for v in [a+.024,e-.024]:
    p=slope(u,v,.56);p.x*=sg
    line(p,p+V((sg*.34,-.24,.47)),.39,al,8)
 for v in [.325,.351,.377,.403,.429,.455]:tile(.16,.49,v,v+.016,1.02,iron)
 for y in [42,92,121]:
  x=sg*(141+(y-40)*.08)
  box(x,y,49.64,12.51,17.6,1.88,iron,2)
  box(x,y,50.52,10,16,1.4,ash,1.5)
  for dy in [-6,5]:box(x,y+dy,51.34,8,1.52,.55,al,.32)
g.end('外舷 / 斜坡换板',.095)
# Differentiate the energy spill and deep lining of each bay.
for x in light.objects:
 if '尾端溢光' in x.name:x.data.energy*=U(.045,.205)
 if 'Exhaust spill' in x.name:x.data.energy*=1.83
 if 'Ion reflection' in x.name:x.data.energy*=3.66
for sg in [-1,1]:
 for j,x in enumerate([18.5,50,81.5]):
  y=-68+j*3
  for z in [-12,11]:
   box(sg*x,y-3,z,22,16,1.4,ash,1.4)
   for k in [-8,-4,0,4,8]:box(sg*x+k,y-3,z+.72,1.7,12,.7,iron,.27)
  area('扩散冷光',(sg*x,y-7,-3),(sg*x,y-2,-12),13,1,2910 if j==0 else 1460,(.23,.61,1))
for k in [2,10,36]:
 mt=M[k];t=mt.node_tree;P=t.nodes.get('Principled BSDF')
 if not P:continue
 power=P.inputs['Emission Strength']
 old=power.links[0].from_socket if power.is_linked else None
 uv=t.nodes.new('ShaderNodeTexCoord');nz=t.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=.049;nz.inputs['Detail'].default_value=2;t.links.new(uv.outputs['Object'],nz.inputs[0])
 rm=t.nodes.new('ShaderNodeMapRange');rm.inputs[1].default_value=.31;rm.inputs[2].default_value=.72;rm.inputs[3].default_value=.38;rm.inputs[4].default_value=1.24;t.links.new(nz.outputs[0],rm.inputs[0])
 mult=t.nodes.new('ShaderNodeMath');mult.operation='MULTIPLY';t.links.new(rm.outputs[0],mult.inputs[0])
 if old:t.links.new(old,mult.inputs[1])
 else:mult.inputs[1].default_value=power.default_value
 t.links.new(mult.outputs[0],power)
