def deform(name,fn):
 me=s.objects[name].data;p=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',p);p=p.reshape(-1,3)
 fn(*p.T);me.vertices.foreach_set('co',p.ravel());me.update()
def console(x,y,z):
 mask=(abs(y+95.4)<1.8)&(z>3)&(z<5.5)
 for a,t,k in [(x,224.8,.48),(y,-95.4,.35),(z,4.33,.36)]:a[mask]=t+(a[mask]-t)*k
deform('泊位 / 梯台与接线箱',console)
box(224.75,-95.4,2.2,1.33,1.52,.51,ash,.22)
box(224.75,-95.4,3.25,.53,.75,1.82,iron,.084)
box(224.75,-95.4,3.98,.64,1.28,.31,fog,.1)
box(224.98,-95.41,4.71,.14,.86,.16,iron)
box(225.06,-95.41,4.73,.05,.53,.051,ice)
for u in [-1,1]:
 pipe([(224.51,-95.4+u*.49,4.4),(224.33,-95.4+u*.54,3.87),(224.44,-95.4+u*.39,2.47),(224,-95.4+u*.42,2.04),(222.4,-95+u,1.17)],.068,rub)
for y in [-96.58,-94.2]:
 line((224.8,y,1.84),(224.8,y,3.41),.065,och,10)
 line((224.8,y,3.4),(223.3,y,3.4),.063,och,10)
g.end('泊位 / 操作柱与防撞栏',.018)
att.inputs[3].default_value=.002
for x in light.objects:
 if '内舱反射' in x.name:x.data.energy*=2.51
for y,z in [(-98,-7),(-71,6),(-66,-9),(-112,6),(-49,8)]:
 area('舱间通道',(215,y,z+2),(210,y+5,z-5),4,1.52,1990 if y<-80 else 2840,(1,.59,.26) if y in (-71,-98) else (.51,.74,1))
 box(215,y,z+2.34,4.3,2.12,.57,iron,.13)
 box(215,y,z+2.05,3.89,1.71,.16,warm if y in (-71,-98) else ice,.061)
for y in [-98,-68]:
 box(209,y,-10.2,7.5,14,.67,ash,.57)
 rails(V((212.7,y-6.2)),V((212.7,y+6.2)),-9.88,och)
 for dy in [-6,6]:strut((204,y+dy,-16),(212,y+dy,-10.32),.63,.71,fog,.11)
 for xx in range(3):box(208,y-4.1+xx*3.49,-8.71,3.1,2.9,2.3,C([iron,fog,ash]),.31)
g.end('内舱 / 暖通层和照明槽',.034)
# Lower the relief of the pod covers. Thin trims catch the key at glancing incidence.
def thinner(x,y,z):
 mask=(z>39)&(y<57)&(abs(x)>160)
 z[mask]=39+(z[mask]-39)*.57
for sg in [-1,1]:
 deform('分离舱 / '+('右舷' if sg>0 else '左舷')+' · 外壳与底龙骨',thinner)
 for a,e,x,h in [(-112,-59,197,37),(-58,1,196,39),(3,54,195,38)]:
  z=39+(h+6.33-39)*.57;y=(a+e)/2
  for q in [-1,1]:
   xx=sg*x+q*22
   box(xx,y,z-.93,1.46,e-a-13,1.21,iron,.33)
   for yy in [a+10,y-3,e-10]:
    box(xx,yy,z-.26,3.22,2.71,.98,ash,.32)
    box(xx,yy,z+.29,1.93,1.38,.38,al,.17)
    for dx in [-1.12,1.12]:bolt(xx+dx,yy,z+.26,.19)
  for k in range(2 if a!=-58 else 1):
   xx=sg*(x+14-k*14);yy=y+U(-5,6)
   box(xx,yy,z+.06,10,14,.27,iron,.74)
   box(xx,yy,z+.27,9.34,13.4,.31,ash if k else fog,.63)
   box(xx,yy-3,z+.47,4,.69,.18,pearl,.09)
   for j in range(27):
    px=xx+C([-4.44,4.42])+U(-.14,.14);py=yy+U(-6,6)
    box(px,py,z+.48,U(.078,.31),U(.21,1.44),.097,C([iron,al,fog]))
  for q in [-1,1]:
   box(sg*x,y+q*((e-a)*.5-7.4),z-1,41,.78,.86,al,.16)
 for j,xx in enumerate([18.5,50.4,81.5]):
  x=sg*xx;y=-68+3*j;z=4.5*(1-j)
  for dx in [-11.83,-8,-4.12,0,4.12,8,11.83]:
   box(x+dx,y-2,z,.51,1,11,iron,.16)
   box(x+dx,y-2.59,z,.31,.23,9.6,ash,.07)
  for dy in [-4.68,0,4.68]:
   box(x,y-2.5,z+dy,25,1.61,.74,ash,.22)
  box(x,y+1,16.6-j*3.6,23.3,12,2.4,ash,1.5)
  for u in range(5):box(x,y-3+u*1.93,17.86-j*3.6,19,.7,.67,iron,.15)
  area('反照槽',(x,y-7,z+6),(x,y+8,26),14,2,U(2900,9100),(.22,.53,1))
g.end('舱盖 / 薄板锁扣及尾部遮光栅',.055)
for j,factor in enumerate([.22,.64,.43,.18,.44,.31]):
 orig=M[10];copy=orig.copy();copy.name='尾部散射 · %02d'%j;nt=copy.node_tree
 power=nt.nodes.get('Principled BSDF').inputs['Emission Strength']
 r=nt.nodes.new('ShaderNodeMath');r.operation='MULTIPLY';r.inputs[1].default_value=factor
 nt.links.new(power.links[0].from_socket,r.inputs[0]);nt.links.new(r.outputs[0],power)
 m.materials.append(copy)
for p in m.polygons:
 if p.material_index!=10:continue
 x,y,z=p.center
 if abs(x)<115 and y<-38:p.material_index=len(m.materials)-6+(3 if x>0 else 0)+min(2,int(abs(x)/33))
# Follow the axis of the berth while retaining the three cuts and lens
def retime(cam,number):
 st,en=[(1,84),(85,180)][number]
 for f in range(st-2,en+3):
  u=(f-st)/(en-st);t=u+.075*sin(pi*u)
  a,target,lens=cine.pose(number,u)
  if number==0:
   a+=V((10,-47+9*t,3.1));target+=V((0,-1,0))
  else:
   a+=V((64,-96,67));target+=V((0,9,-5))
  cam.location=a;cam.rotation_quaternion=(target-a).to_track_quat('-Z','Y');cam.data.dof.focus_distance=(target-a).length
  cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_quaternion',frame=f);cam.data.dof.keyframe_insert('focus_distance',frame=f)
retime(cams[0],0);retime(cams[1],1)
