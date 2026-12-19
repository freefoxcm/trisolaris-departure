ships=hold
# Triangular infills at the four corners of the lower deck.
for sx in [-1,1]:
 for sy in [-1,1]:
  poly=[(40.66,68.04),(46.03,62.67),(46.03,68.04)]
  if sx*sy<0:poly.reverse()
  g.loft([[(sx*x,CY+sy*y,z) for x,y in poly] for z in [19,30]],ash)
  y=CY+54*sy
  for dy in [-2.77,2.77]:
   for z in [36,42,48,52]:
    line((51*sx,y+dy,z),(51.44*sx,y+dy,z),.23,al,8)
  box(50.7*sx,y,41,.61,4.32,12,iron,.23)
  for q in range(3):
   box(51.13*sx,y,36.81+3.56*q,.32,3.71,3.31,ash,.1)
   box(51.34*sx,y,36.27+3.56*q,.22,2.7,.26,steel)
  for z in [31.13,46.44,53.1]:
   for j in range(3):
    box(50.66*sx,y,z+j*.38,.63,4.89,.21,och)
  for d in [-1,1]:
   line((51.42*sx,y+d*2.21,30),(51.42*sx,y+d*2.21,55),.21,cu if d<0 else steel,12)
   for z in [32,35.6,40.1,45.27,50,54]:
    box(51.4*sx,y+d*2.21,z,.69,.6,.26,iron,.11)
g.end('机库 / 井角补板及导轨罩',.025)
for sg in [-1,1]:
 for j in range(5):
  y=CY+(j-2)*38
  # Inset wicket, latch frame and local conduit on each service bay
  dy=(1 if j%2==0 else -1)*12
  xx=sg*99.34
  box(xx,y+dy,32.44,1.94,4.68,4.91,iron,.35)
  box(sg*98.29,y+dy,32.3,.24,3.95,4.51,fog)
  box(sg*98.11,y+dy,32.28,.17,3.52,4.31,ash)
  for k in (-1,1):
   box(sg*97.97,y+dy+k*1.55,32.34,.22,.22,4.44,och)
  box(sg*97.98,y+dy,33,.14,1.6,1,27)
  box(sg*97.94,y+dy-1.15,31.94,.23,.14,.73,steel)
  box(sg*98.07,y+dy,34.63,.83,4.22,.49,iron)
  box(sg*97.86,y+dy,34.34,.38,2.41,.15,warm)
  for q in range(3):
   yy=y-dy*.61+q*2.2
   box(sg*99.75,yy,41,.21,1.94,2.7,iron)
   box(sg*99.6,yy,41,.14,1.67,2.19,27 if j!=1 else 28)
  for z in [46.4,47.27]:
   line((sg*97.58,y-19,z),(sg*97.58,y+19,z),.18,steel if z>47 else cu)
   for dy0 in [-13,-5,4,14]:
    box(sg*97.87,y+dy0,z,1,.33,.58,iron,.14)
  box(sg*100,y,46.9,1.43,6.17,2.82,ash)
  for q in range(1+j):
   box(sg*99.14,y-2.36+q*1.08,46.86,.34,.55,1.71,mark)
  # gate lights and jamb panels
  for side in [-1,1]:
   yy=y+side*15.4
   for z in [32.4,44.1]:
    box(sg*98.84,yy,z,1.01,1.44,2.8,ash,.32)
    box(sg*98.31,yy,z,.21,.66,1.86,ice if z==44.1 else paint)
    for v in [-.59,.59]:box(sg*98.14,yy,z+v,.18,.86,.116,iron)
  # floor lanes, threshold scuffing
  for h0 in [-1,1]:
   tick((sg*96,y+11*h0,30.021),(sg*86,y+11*h0,0),.42,.04,paint)
  for t in range(18):
   yy=y+C([-6.62,-5.83,5.86,6.18])+U(-.45,.4)
   tick((sg*96,yy,30.034),(sg*U(82,95),yy+U(-.37,.49),0),U(.07,.29),.027,38)
 for j,x in enumerate([-68,-35,0,35,68]):
  y=CY+sg*93.69
  for k in [-1,1]:
   px=x+k*8.44
   box(px,y,39.5,.42,.91,18.8,steel,.1)
   for z in [33.3,38,43.11,47.55]:
    box(px,y-.28*sg,z,1.13,.83,1.61,ash)
    box(px,y-.74*sg,z,.82,.14,.56,och)
   for z in [32.71,35.22,38.66,46.11]:
    box(x+k*4.11,y+sg*.46,z,7.4,.32,.13,iron)
   box(x+k*1.02,y,37,.41,.42,1.91,iron)
   for dx in [-1.72,1.72]:box(x+k*4.33+dx,y,42.6,.17,.16,1.36,steel)
  box(x,y,50.4,14,.96,.37,iron)
  for k in [-1,1]:strut((x+k*7,y,50),(x+k*8.52,y-2.36*sg,53.47),.53,.61,steel,.14)
 # walkway service run above the doors
 for yy in [CY-92,CY+92]:
  line((sg*94,yy,51),(sg*2,yy,51),.27,ash)
  line((sg*94,yy,51.9),(sg*2,yy,51.9),.16,cu)
  for k in range(8):
   box(sg*(8+k*11),yy,51.41,.46,1.2,2.22,iron)
g.end('机库 / 检修门、窗带和接线槽',.024)
# Dark low apron slabs and recessed tie-downs on existing parking squares.
for sg in [-1,1]:
 for j,y in enumerate(([317,387,482,576] if sg>0 else [330,414,496,564])):
  x=sg*(207 if j==3 else 202)
  slab(x,y,30.23,45,72.714,72.773,26 if j%2 else 25,3.91)
  for k in [-1,1]:
   for u in [-1,1]:
    xx=x+k*12.6;yy=y+u*16.32
    tick((xx,yy,72.77),(xx-4.27*k,yy,0),.41,.043,mark)
    tick((xx,yy,72.77),(xx,yy-5.5*u,0),.41,.043,mark)
    line((xx-1.1*k,yy-1.21*u,72.76),(xx-1.1*k,yy-1.21*u,72.83),.67,iron,12)
    line((xx-1.1*k,yy-1.21*u,72.82),(xx-1.1*k,yy-1.21*u,72.87),.316,steel,8)
   for dy0 in [-4,0,4]:
    slab(x+k*13.46,y+dy0,1,2.8,72.76,72.86,iron,.26)
    slab(x+k*13.46,y+dy0,.54,2,72.83,72.89,6 if dy0==0 else steel,.12)
  for q in [-1,1]:
   tick((x+q*1.8,y+2,72.77),(x+q*5.16,y+2,0),.51,.041,19)
   tick((x,y+2+q*1.8,72.77),(x,y+2+q*5.16,0),.51,.041,19)
  stroke(x-2,y-12,72.77,str(j+1),4,5.71,.69,mark)
  for k in range(9):
   xx=x+U(-7,7);yy=y+U(-10,10)
   tick((xx,yy,72.778),(xx+U(-.11,.1),yy+U(.68,4.31),0),U(.025,.12),.009,38)
g.end('停机坪 / 空泊位与低平系留点',.01)
