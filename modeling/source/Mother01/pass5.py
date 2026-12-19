# Replace the duplicate ladder with its original one, at a 74 cm reach.
bm=bmesh.new();bm.from_mesh(m)
selected=[v for v in bm.verts if 224.0<v.co.x<224.5 and -99.04<v.co.y<-96.97 and 1.78<v.co.z<12.46]
isle=set(selected)
while selected:
 v=selected.pop()
 for e in v.link_edges:
  u=e.other_vert(v)
  if u not in isle:isle.add(u);selected.append(u)
remove=[v for v in isle if 224.0<v.co.x<224.5 and -99.04<v.co.y<-96.97 and 1.78<v.co.z<12.46]
assert len(remove)>100 and len(remove)<1800
bmesh.ops.delete(bm,geom=remove,context='VERTS')
bm.to_mesh(m);bm.free();m.update()
att.inputs[3].default_value=.0058
# Lifeline stanchions, exposed electrical conduit, call station
for y in [-103.34,-100.72]:
 box(223.12,y,12.56,2.54,.14,.39,och,.06)
 rails(V((222,y)),V((224.36,y)),12.47)
for yy in [-102.39,-101.61]:
 for j in range(10):
  line((224.36,yy,2.15+j),(224.36,yy,2.15+j+.12),.099,ash,10)
box(224.7,-98.14,9.67,1.86,3.26,1.15,ash,.26)
for yy in [-99,-97.55]:
 pipe([(224.71,yy,9.43),(224.63,yy,8.28),(225,yy,7.29),(225,yy,6.08)],.122,cu if yy==-99 else al)
box(224.8,-95.4,4.33,.81,3.42,1.94,ash,.22)
box(225.25,-95.4,4.35,.19,3,1.71,iron,.07)
for j in range(5):
 for k in range(2):line((225.33,-96.5+.51*j,4.05+k*.53),(225.48,-96.5+.51*j,4.05+k*.53),.136,al if j else och,10)
# Different anchor points at the upper and lower landings
for yy in [-103.22,-100.81]:
 strut((223,yy,11.3),(224.1,yy,12.16),.2,.21,iron)
 strut((223,yy,1.93),(224.32,yy,2.15),.23,.26,fog)
g.end('泊位 / 梯台与接线箱',.026)
# Dark insulated sleeves and satin metal
for k in [cu,al]:
 q=M[k].node_tree.nodes['Principled BSDF'].inputs;q['Metallic'].default_value=.48 if k==cu else .63;q['Specular IOR Level'].default_value=.27
 for n in M[k].node_tree.nodes:
  if n.type=='MAP_RANGE':
   n.inputs[3].default_value=.475 if k==cu else .352;n.inputs[4].default_value=.79 if k==cu else .624
for i in [-2,-1,0,1,2]:
 x=i*10.8;z=50.2-1.3*abs(i);r0=5.33 if not i else 4.18
 for y,e in [([(18,25),(38,47),(60,72),(54,76),(35,49)][i+2]),([(57,70),(68,77),(17,23),(17,26),(62,78)][i+2])]:
  line((x,y,z),(x,e,z),r0,patina if i%2 else ash,36)
  for dy in [y+.49,e-1.02]:
   line((x,dy,z),(x,dy+.47,z),r0+.18,iron,36)
for sg in (-1,1):
 for y in [25,98,134]:
  x=sg*125
  box(x,y+14,53.32,25,7,7,ash,1.2)
  for dy in [12,16]:
   box(x,y+dy,56.74,26,1.28,1.37,fog,.41)
   for dx in [-10,-4,4,10]:bolt(x+dx,y+dy,57.45,.24)
 for x,y in [(54,16),(73,91),(48,60),(85,132)]:
  x*=sg
  for j in range(3):
   box(x+1.53*j,y,69.46 if y<=25 else 73.57,1.31,3.6,1.1,ash,.14)
 for j,(a,e,x,z) in enumerate([(3,36,87,62),(38,77,89,63),(78,105,90,63),(107,145,93,64)]):
  xx=x*sg
  beam([(a,xx,z-2,10,4,1.6),(a+4,xx,z+1,13,6,2),(e-3,xx,z+1,13,6,2),(e,xx,z,9,5,2)],ash if j%2 else fog)
  for q in range(2 if sg==1 else 3):
   yy=a+5+q*(e-a-11)/(1 if sg==1 else 2)
   box(xx,yy,z+4.1,10,3.6,1.21,iron,.41)
   box(xx,yy,z+4.7,6.1,2.2,.94,fog,.41)
   for dx in [-4,4]:bolt(xx+dx,yy,z+4.8,.34)
 # Longitudinal service strip, nested sloping cowls
 for (x,y,z,w,l0) in [(64,-14,59,34,19),(69,94,75.91,30,12)]:
  if y<0:continue
  for dx in [-1,1]:
   for dy in [-1,1]:
    box(sg*x+dx*13,y+dy*5,z+.3,1.81,1.44,1.22,iron,.34)
    bolt(sg*x+dx*13,y+dy*5,z+.99,.27)
g.end('肩部 / 分段隔热与搭接卡座',.062)
# Reinforce the ventral keel with long segmented recessed service channels and working lights
for sg in [-1,1]:
 for i,(a,e,x,z,w) in enumerate([(-13,46,109,-45,28),(47,158,118,-49,40),(159,223,114,-49,34),(227,298,112,-47,29),(303,382,102,-57,38),(384,490,99,-57,32),(494,589,102,-55,27),(592,669,105,-48,21)]):
  xx=x*sg
  beam([(a,xx,z+4,w-9,8,3),(a+8,xx,z,w,12,4.9),(e-7,xx,z,w,12,4.9),(e,xx,z+3,w-7,8,3)],ash if i!=2 else fog)
  box(xx,(a+e)/2,z-6,w-8,e-a-15,2,iron,2.6)
  for j in [-1,0,1]:
   px=xx+j*(w-13)*.31
   line((px,a+10,z-7),(px,e-10,z-7),1.23,cu if j==sg else ash,16)
   for yy in (a+14,e-14):line((px,yy,z-7),(px,yy+1,z-7),1.56,al,12)
  for y in [a+13,(a+e)*.5,e-12]:
   box(xx,y,z-7.7,w-4,2.4,3.1,fog,.52)
  if (i+sg)%3!=0:
   y=a+(e-a)*(.32 if sg>0 else .7)
   box(xx,y,z-7.22,w-3,17,4.1,ash,2)
   box(xx,y,z-9.5,w-7,12,.87,fog,1.64)
   box(xx,y,z-10.11,w-12,1,.52,red,.23)
  if i in [1,3,4,6]:
   box(xx,a+11,z-8.7,9,2,1.29,iron,.36)
   box(xx,a+11,z-9.51,5,.9,.48,warm if i in (1,6) else ice)
   area('底部廊灯',(xx,a+11,z-10.3),(xx,a+34,z-6),5,.6,890,(1,.56,.23) if i in [1,6] else (.47,.72,1))
 for y in [344,385,463,532]:
  x=sg*209;z=-46
  beam([(y,x,z+3,18,9,3),(y+7,x,z,24,12,4),(y+27,x,z,24,12,4),(y+33,x,z+4,19,8,2)],fog)
  for k in range(5):box(x,y+9+3.61*k,z-6,16,2.2,2.3,iron,.41)
 for a,e in [(25,116),(122,179),(181,257),(265,346),(354,459),(469,537)]:
  z=-62 if a<354 else -57
  beam([(a,sg*27,z,9,6,2),(a+8,sg*29,z-2,14,10,2.6),(e-8,sg*29,z-2,14,10,2.6),(e,sg*27,z,9,6,2)],ash)
  for j in [-1,1]:line((sg*29+j*3,a+9,z-7),(sg*29+j*3,e-8,z-7),1.3,iron if j==1 else al,18)
  for yy in (a+12,e-12):box(sg*29,yy,z-7.5,14.6,2,3,fog,.32)
g.end('舰腹 / 分层廊道、承力梁和底舱',.138)
# Annular heat shield segments of different lengths and hot-face finish
for sg in (-1,1):
 for j,x in enumerate([169,202]):
  for h in [-12,12]:
   xx=sg*x
   for i in range(24):
    t=i*tau/24
    def pt(angle,r,y):return V((xx+r*cos(angle),y,h+r*sin(angle)))
    y=-181-(1.5 if j else 0)-(.8 if h>0 else 0)-.35*sin(t*3)
    strut(pt(t,10.73,-172),pt(t,10.18,y),2.03,1.93,C([ash,ash,iron,fog]),.36)
    strut(pt(t,8.91,-178),pt(t,8.74,y+.37),1.31,1.31,patina if i%3 else al,.29)
    line(pt(t,10.1,y+.44),pt(t+.27,10.1,y+.44),.249,al,8)
    if i%3==0:line(pt(t,10,y+.1),pt(t,10,y-.36),.265,iron,8)
   area('尾端溢光',(xx,-185,h),(xx+9,-177,h),6,6,3900,(.22,.56,1))
g.end('尾端 / 分瓣陶瓷环',.066)
for x in sky.objects:
 if x.name=='Sun.001':x.data.energy*=1.34
 if x.name=='Sun.004':x.data.energy*=1.37
