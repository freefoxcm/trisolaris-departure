ships=liftgroup
# Local origin is the centre of the walking surface. All details belong to this mesh.
section(0,0,[(85,129,6,-5.18),(89.7,133.7,6,-3.8),(89.7,133.7,6,-1.12),(89,133,6,-.87)],iron)
slab(0,0,90,134,-1.23,-.42,steel,6)
slab(0,0,89.83,133.83,-.59,-.128,rub,6)
slab(0,0,89.63,133.63,-.19,-.085,25,6)
# Joint layout follows the travel rails and longitudinal load beams
for i,(x0,x1) in enumerate([(-38.61,-27.29),(-27.29,-13.49),(-13.49,13.49),(13.49,27.29),(27.29,38.61)]):
 split=[-60.68,-44.12,-25.6,-8.4,8.4,25.6,44.12,60.68] if i in [1,3] else [-60.68,-35.33,-17.26,17.26,35.33,60.68]
 for j,(y0,y1) in enumerate(zip(split,split[1:])):
  cx=(x0+x1)/2;cy=(y0+y1)/2
  slab(cx,cy,x1-x0-.14,y1-y0-.14,-.139,0,37 if i==2 or (i+j)%5 else 26,.53)
  for a in [-1,1]:
   for d in [-1,1]:
    xx=cx+a*((x1-x0)/2-.91);yy=cy+d*((y1-y0)/2-.91)
    line((xx,yy,-.041),(xx,yy,.004),.26,iron,10)
    line((xx,yy,-.01),(xx,yy,.018),.144,steel,6)
for sg in [-1,1]:
 for j in range(10):
  y=(j-4.5)*12.15;x=sg*41.67
  slab(x,y,5.81,12,-.14,.002,ash if j!=3 else fog,.41)
  slab(x,y,3.31,7.71,-.011,.049,iron,.27)
  for u in [-1,1]:
   slab(x+u*1.18,y,.53,7.21,.036,.079,steel,.1)
  for dy in [-2.26,0,2.26]:slab(x,y+dy,1.31,1.16,.031,.088,patina,.16)
  slab(sg*38.06,y,.61,11.6,-.015,.033,paint)
  if j in (0,4,5,9):slab(sg*43.79,y,.48,6,-.018,.115,ice,.16)
 for j in range(8):
  x=(j-3.5)*9.64
  slab(x,63.73*sg,9.53,5.84,-.139,.012,ash,.32)
  for k in [-1,0,1]:
   tick((x+k*2.43-1,sg*62.27,.011),(x+k*2.43+1,sg*65.37,0),1.15,.026,paint if j not in [1,6] else mark)
  slab(x,sg*60.08,8.93,.71,-.02,.04,paint)
 for y in [-54,54]:
  box(44.58*sg,y,-3.05,1.77,5.85,4.1,ash,.22)
  for k in [-1,1]:box(45.43*sg,y+k*1.74,-2.65,.31,1.11,3.66,al,.12)
 for y in [-43,-21,0,21,43]:
  box(44.69*sg,y,-2.44,.44,7.92,1.36,iron,.14)
  box(44.95*sg,y,-2.38,.12,5.91,.33,warm,.051)
  box(sg*34.7,y,-.016,2.41,4.36,.064,rub,.21)
  for u in [-1,1]:
   box(sg*34.7+u*.76,y,.03,.18,3.81,.064,steel,.056)
  for u in [-1.32,0,1.32]:box(sg*34.7,y+u,.034,1.44,.28,.08,19)
 for v in [-1,1]:
  x=sg*30.63;y=v*49.45
  tick((x,y,-.004),(x-11.48*sg,y,0),.84,.038,mark)
  tick((x,y,-.004),(x,y-v*9.11,0),.84,.038,mark)
  tick((sg*38.83,v*64.62,-.08),(sg*42.73,v*60.72,0),2.24,.14,19)
 for y in range(-40,42,8):
  tick((sg*30.63,y,-.006),(sg*30.63,y+3.5,0),.33,.038,mark)
 for x in [-29,-15,0,15,29]:box(x,sg*32,-5.37,2.12,60,1.36,ash,.19)
for i in range(8):
 band(0,0,-.002,21.1,21.85,i*pi/4+.065,(i+1)*pi/4-.065,.042,39,12)
 band(0,0,-.002,18.46,18.75,i*pi/4+.031,(i+1)*pi/4-.031,.033,19,12)
for r in [-1,1]:
 tick((r*24,0,-.002),(r*17.62,0,0),.78,.041,mark)
 for y in [27,32,37]:slab(0,r*y,.72,2.83,-.008,.035,mark)
stroke(-10,-5,0,'L',5.41,10,1.13,mark)
stroke(-2.21,-5,0,'0',6.21,10,1.13,mark)
stroke(5.55,-5,0,'1',3.04,10,1.13,paint)
for j in range(115):
 x=C([-25,-23,21,24])+U(-1.8,1.8);y=U(-46,37)
 tick((x,y,.004),(x+U(-.32,.32),y+U(.46,8.75),0),U(.028,.182),.014,38)
lift=g.end('L01 · 中央升降台 [Z 30–72 m]',.014)
lift.location=(0,CY,72)
lift.lock_location=(True,True,False);lift.lock_rotation=(True,True,True);lift.lock_scale=(True,True,True)
con=lift.constraints.new('LIMIT_LOCATION');con.name='下层 30 m  |  上层 72 m';con.owner_space='LOCAL';con.use_min_z=con.use_max_z=True;con.min_z=30;con.max_z=72;con.use_transform_limit=True
lift['操作']='选中本体按 G Z 移动，或在 N 面板设置位置 Z。上层 72 m，下层 30 m。'
lift['行程（米）']=42.0
lift['外形']='约 90 × 134 m，四角切角，顶部标线和底部梁随台同步。'
lift.color=(.18,.23,.26,1)
