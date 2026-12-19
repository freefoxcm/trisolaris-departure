# Four-sided flight-deck coaming over the clear aperture. All local hull coordinates in metres.
for sg in (-1,1):
 xx=sg*47;yy=CY+69*sg
 slab(sg*47.7,CY,2.85,126,58.7,72.04,iron)
 slab(0,CY+69.7*sg,82,2.85,58.7,72.04,iron)
 for j in range(9):
  y=CY+14*(j-4)
  slab(48.9*sg,y,4.96,13.86,71.92,72.13,ash if j%3 else fog,.32)
  slab(46.79*sg,y,.37,13.12,72.123,72.176,al)
  for v in (-5.32,5.32):
   slab(50*sg,y+v,1.82,1.48,72.08,72.24,iron,.27)
   slab(50*sg,y+v,.91,1.04,72.22,72.31,steel,.09)
  if j in (0,3,5,8):
   slab(48.71*sg,y,1.84,5.11,72.11,72.22,rub,.3)
   for i in (-1,0,1):slab(48.71*sg,y+i*1.43,.85,1.06,72.19,72.31,ice,.17)
  else:
   for i in range(6):
    tick((sg*47.56,y-5.7+i*2,72.123),(sg*49.82,y-4.6+i*2,0),.72,.039,paint)
  # inner face recesses
  box(46.22*sg,y,65.25,.22,13.7,11.4,ash)
  box(46.04*sg,y,65.7,.22,12.2,8.33,iron)
  for z in [62.16,68.98]:box(45.9*sg,y,z,.14,11.83,.41,steel)
  if j%2:
   box(sg*45.88,y,67.49,.18,7.34,.48,warm)
   area('井沿 · 工作光',(sg*45.52,y,66.7),(sg*36,y,31),7,.57,2450,(1,.576,.3))
  else:
   for dy in [-4,-2,0,2,4]:box(45.87*sg,y+dy,65.35,.15,.82,4.9,ash)
 for j in range(6):
  x=(j-2.5)*13.54
  slab(x,CY+69.96*sg,13.4,3.19,71.9,72.13,ash if j%2 else fog,.31)
  slab(x,CY+68.85*sg,13,.37,72.11,72.19,al)
  for i in range(6):
   tick((x-5.71+i*2,CY+sg*69.24,72.125),(x-4.94+i*2,CY+sg*71.12,0),.71,.039,paint if j not in (0,5) else mark)
  box(x,CY+sg*68.21,65.53,13.31,.22,12.33,ash)
  box(x,CY+sg*68.04,65.48,11.68,.19,9.8,iron)
  for z in [62.91,64.71,66.51,68.31]:
   box(x,CY+sg*67.88,z,10.7,.33,.9,steel if z>68 and j%2 else ash)
 for side in [-1,1]:
  p=V((sg*47,CY+side*63,0));q=V((sg*41,CY+side*69,0))
  tick((p.x,p.y,58.5),q,1.24,13.54,iron)
  tick((p.x+sg*1.43,p.y+side*1.43,71.96),(q.x+sg*1.43,q.y+side*1.43,0),4.37,.25,fog)
  for v in [.23,.5,.77]:
   x,y,z=p.lerp(q,v)
   slab(x+sg*1.42,y+side*1.42,1.24,1.24,72.2,72.35,ice,.31)
 # Guides at the four edges of each landing
 for i in [-1,1]:
  y=CY+i*54
  box(sg*48.3,y,43.6,4.47,5.38,54,iron,.57)
  for side in [-1,1]:
   box(sg*46.14,y+side*1.96,44,.87,.61,55,al,.18)
   box(sg*48.76,y+side*2.9,40,3.63,.63,44,fog,.26)
  box(sg*46.04,y,44,.41,2.7,55,rub)
  for j in range(29):box(sg*45.83,y,21+j*1.68,.18,2.51,.67,steel)
  for z in [22,34,49,58]:
   box(sg*49.13,y,z,5.8,7.42,1.57,fog,.44)
   box(sg*49.13,y,z+.8,5.4,5.85,.74,iron,.34)
  box(sg*48.37,y,72.27,4.1,5.8,.49,iron,.54)
  box(sg*48.37,y,72.51,3.71,5.32,.26,fog,.51)
  for dy in [-1.5,0,1.5]:box(sg*48.37,y+dy,72.69,2.44,.48,.21,steel)
g.end('井道 / 防撞围板、收边和四组立导轨',.046)
# continuous room, pit and two wide maintenance bays
slab(0,CY,215,205,15.94,18.12,iron,1.1)
for sg in [-1,1]:
 slab(76.31*sg,CY,61.02,203.49,17.9,29.67,iron,1.1)
 slab(0,CY+84.88*sg,92,34.12,17.82,29.67,iron)
 box(106.42*sg,CY,39,2.31,205.2,42,ash)
 box(0,CY+101.24*sg,39,214,2.44,42,ash)
 slab(76.56*sg,CY,60.1,204,58.35,59.38,iron)
 slab(0,CY+84.9*sg,93.14,32.6,58.35,59.38,iron)
 for side in [-1,1]:
  p=V((sg*46.62,CY+side*62.6,0));q=V((sg*40.6,CY+side*68.63,0))
  tick((p.x+sg*3.65,p.y+side*3.65,58.34),(q.x+sg*3.65,q.y+side*3.65),10.2,1.44,iron)
  tick((p.x,p.y,17.8),q,1.24,12.18,iron)
 for i in range(10):
  y=CY+(i-4.5)*20
  slab(sg*75.86,y,59.79,19.97,29.59,30,26,.14)
  box(sg*46.58,y,29.95,1.28,19.96,.1,al)
  for a in [-1,1]:
   box(sg*(68+12*a),y,30.016,.31,19.62,.04,paint)
   for p in [0,1]:
    x=sg*(60.6+15.18*p)
    box(x,y+a*7,30.03,1.85,.26,.034,39)
  for dy in (-8,8):
   slab(sg*50.21,y+dy,3.38,.62,30,30.067,mark)
  for i0 in range(15):
   x=sg*U(49,83);v=U(-8,6)
   tick((x,y+v,30.015),(x+U(-.13,.13),y+v+U(.31,2.81),0),U(.036,.24),.013,38)
 for k in range(6):
  slab((k-2.5)*15.32,CY+sg*83.92,15.28,31.96,29.59,30,26)
 box(0,CY+68.37*sg,29.97,91.5,.76,.08,steel)
 box(0,CY+71.31*sg,30.035,88,.41,.07,paint)
 for x in [-38,-21,21,38]:
  box(x,CY+sg*67.93,26.7,9,.16,.42,ice)
g.end('机库 / 地坪、井底和封闭舱壁',.057)
# Gallery bulkheads, upper glazed control rooms with partial openings, crane and ribs
for sg in [-1,1]:
 for j in range(5):
  y=CY+(j-2)*38
  box(sg*103.4,y,42,5,36.85,23.7,fog,.92)
  box(sg*100.73,y,38.61,.44,30.4,16.2,rub)
  bottom=31.2+([.1,3,1,5,.17] if sg==1 else [3.43,.4,5.2,.1,2.4])[j]
  for k in range(8):
   ht=(45.36-bottom)/8
   box(sg*100.28,y,bottom+ht*(k+.5),.74,29.5,ht-.075,ash if k!=1 else fog)
  box(sg*99.84,y,bottom,.41,29.53,.4,och)
  box(sg*100,y,47.36,3.61,35.41,2.49,iron,.39)
  for k in [-1,1]:
   box(sg*99.6,y+k*15.3,38.1,1.61,1.33,16.23,iron,.43)
   box(sg*98.67,y+k*15.3,40,.31,.86,7,och)
   box(sg*98.81,y+k*10,46.46,.61,7,.49,ice)
  box(sg*101,y,51,4.62,33.85,4.59,27,.46)
  for i in range(11):
   box(sg*98.6,y-15+i*3,51,.33,2.67,2.33,C([28,28,27,27,ice if (j+i)%5==0 else 27]))
  box(sg*98.62,y,48.65,9,36,.87,steel,.45)
  rails(V((sg*94.37,y-16)),V((sg*94.37,y+16)),49.08,och)
  x=sg*103
  for z in [53.88,54.86]:line((sg*96,y-19,z),(sg*96,y+19,z),.37,cu,14)
  for p in [y-19,y+19]:
   if p==y+19 and j!=4:continue
   box(sg*98,p,43.9,10,2.22,28.8,iron,.55)
   box(sg*92.75,p,43.74,1.24,1.8,28.52,ash,.32)
   strut((sg*93,p,43),(sg*80,p,56),2.1,2.2,steel,.35)
   box(sg*76.11,p,57.37,59.7,2.44,2.2,ash,.37)
   box(sg*76.11,p,56.12,59.7,2.89,.38,steel,.14)
  box(sg*77,y,57.8,39,2,1.4,iron,.34)
  box(sg*77,y,56.97,34,1.55,.34,warm if j in (0,3) else ice,.16)
  area('列架灯',(sg*74,y,56.32),(sg*68,y,30),27,2,17520 if j!=2 else 21200,(1,.61,.33) if j in (0,3) else (.64,.79,1))
  area('工作台灯',(sg*97,y,45.17),(sg*87,y+4,30),6,.91,3140,(1,.52,.23))
 for x in [-84,-48,-22,22,48,84]:
  y=CY+sg*98
  box(x,y,43.71,4.54,5.48,28,fog,.52)
  box(x,y-3*sg,43.9,2.64,1.12,22,iron,.31)
  for z in [34,37,50,53]:box(x,y-sg*3.68,z,2.31,.49,.72,och)
 for x in [-68,-35,0,35,68]:
  y=CY+97*sg
  box(x,y,41.6,20,5,23.6,iron,1.16)
  for side in [-1,1]:
   box(x+side*4.42,y-sg*2.69,39.5,8.61,.83,17.94,ash)
   box(x+side*4.23,y-sg*3.11,42.6,6.51,.34,1.29,27)
  box(x,y-3.4*sg,50,13,.62,.53,warm)
  box(x,y-2*sg,53.97,15,8,1.22,steel,1.34)
  area('端面灯',(x,y-4.39*sg,49),(x,y-16*sg,30),10,.86,3810,(1,.62,.41))
 for k in [51,86]:
  box(sg*k,CY,55.2,1.48,194,1.58,och,.35)
  box(sg*k,CY,54.36,2.51,193,.41,iron,.17)
 y=CY+sg*24
 box(sg*68.5,y,53.34,39,4.2,2.1,och,.54)
 for dy in [-2.3,2.3]:box(sg*68.5,y+dy,53.37,39,.44,.67,iron)
 box(sg*72,y,51.44,6.4,6.8,2.13,ash,.61)
 for dx in [-1.55,1.55]:
  line((sg*72+dx,y,51.3),(sg*72+dx,y,44.4),.117,steel)
 box(sg*72,y,44.3,4.65,1.86,1.43,och,.43)
g.end('机库 / 维修隔间、观察廊与桥式吊架',.05)
# Few anchored tool pallets and open service racks in the pockets. Clear route across the floor.
for i,(x,y) in enumerate([(-91,396),(89,405),(-87,477),(84,515),(31,363),(-64,541),(89,468)]):
 box(x,y,30.31,8.6,11.6,.62,iron,.29)
 for j in (-1,1):
  height=U(2.45,4.32)
  slab(x,y+j*2.73,7.4,5.28,30.6,30.6+height,C([fog,ash,och]),.57)
  for u in (-1,1):
   box(x+u*2.31,y+j*2.73,30.65+height/2,.45,5.43,height+.2,iron)
   box(x+u*3.71,y+j*2.73,30.2+height,.12,2,.54,mark)
g.end('机库 / 牵引货架和备件箱',.063)
