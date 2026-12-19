# Broad shoulder returns: break the specular lobe and lower the visual edge.
slate=pmat('哑光陶金 · 肩甲',(.157,.17,.184),.44,.515,.32)
nickel=pmat('镍钛 · 更换板',(.254,.26,.244),.53,.454,.26)
zircon=pmat('喷砂氧化铝',(.205,.186,.162),.54,.539,.43)
for k in (slate,nickel,zircon):
 M[k].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.29
ks=addmat(slate);kn=addmat(nickel);kz=addmat(zircon)
for p in m.polygons:
 x,y,z=p.center
 if 110<abs(x)<173 and -9<y<195 and 23<z<57 and p.area>18 and p.material_index not in [4,5,6,10]:
  p.material_index=ks if x>0 else kn
m.update()
for sg in [-1,1]:
 me=s.objects['中段 / '+('右肩' if sg>0 else '左肩')+' · 分层舱盖'].data
 for k in [slate,nickel,zircon]:me.materials.append(M[k])
 for p in me.polygons:
  x,y,z=p.center
  if abs(x)>104 and z>33 and p.area>22:p.material_index=len(me.materials)-3
  if 35<abs(x)<103 and p.area>35 and z>44 and abs(p.normal.z)<.98:
   p.material_index=len(me.materials)-(2 if y<66 and x<0 else 1 if -30<y<22 else 3)
 me.update()
 for i,(y0,y1) in enumerate([(13,34),(35,71),(72,90),(91,114),(115,155)]):
  if sg<0 and i in (0,2):continue
  x=sg*(149+.066*(y0-32));z=49.1+(y0-72)*.012
  yr=(y0+y1)/2
  box(x,yr,z,13,y1-y0-.2,2.2,iron,1)
  box(x,yr,z+1.02,12.21,y1-y0-1.03,1.51,nickel if i==1 else slate,.87)
  for yy in [y0+2,y1-2]:
   for u in [-1,1]:
    bolt(x+u*4.61,yy,z+1.86,.34)
  if i in [1,3]:
   box(x,yr,z+1.82,7.5,y1-y0-7,.59,iron,.67)
   for j in range(7):
    box(x,yr+j*1.7-5,z+2.2,6,.74,.43,fog)
  else:box(x,yr,z+1.87,4.1,1.2,.33,och)
 # attachment points on the sloping leading-edge doors
 for j,(a,e,z,t,x,w) in enumerate([(-26,8,53,65,62,35),(11,34,65,69,63,35),(85,102,72,73,66,34),(143,173,73,65,73,34)]):
  for sign in [-1,1]:
   xx=sg*(x+sign*(w*.5-1.6))
   for yy in [a+2,e-2]:
    ht=z+(t-z)*(yy-a)/(e-a)+3.57
    box(xx,yy,ht,2.64,2.64,1.04,iron,.31)
    bolt(xx,yy,ht+.55,.42)
   if (sg+j)%2==0:
    strut((xx,a+2,z+4.25),(xx,e-2,t+4.27),.48,.39,al,.12)
  if (j,sg) in [(0,1),(1,-1),(3,1)]:
   for r in range(4):
    x0=sg*(x-6+r*1.2);ya=a+3;ye=a+7
    strut((x0,ya,z+4.83),(x0+sg*1.12,ye,z+4.85+4*(t-z)/(e-a)),.65,.24,och if r==1 else pearl)
g.end('中后段 / 陶金薄边与斜面分板',.051)
# a serviced manifold on starboard, service taps, gauze and a folded heat shield on port
for i in [-2,-1,0,1,2]:
 xx=i*10.8;zz=50.2-1.3*abs(i);rad=4.31 if i else 5.38
 for a,e,k in [(-1,12,iron),(17+i,24+i,slate),(35,45+i*2,zircon if i<0 else ash),(58+i,70+i,nickel if i==1 else patina),(82,89,iron)]:
  if a<0:continue
  if i==1 and a==35:continue
  line((xx,a,zz),(xx,e,zz),rad,k,32)
  for j in range(9):
   phi=U(.4,2.76);dy=U(.18,1.04)
   x0=xx+(rad+.025)*cos(phi);z0=zz+(rad+.025)*sin(phi)
   line((x0,a-.19,z0),(x0+.08,a+dy,z0),.092,iron if j%3 else cu,6)
 for yy in (23+i,66-i):
  line((xx,yy,zz+rad-.9),(xx,yy,zz+rad+.6),1.12,iron,16)
  line((xx,yy,zz+rad+.55),(xx,yy,zz+rad+.88),.83,och if i in [1,-2] else ash,12)
for j in range(4):
 y=42.5+j*3.6
 box(-21,y,55.5,21,3.43,.61,iron,.3)
 box(-21,y,55.9,20.1,3.07,.48,ash if j!=1 else fog,.27)
 for x in [-29,-13]:bolt(x,y,56.19,.25)
for y in (40,56.2):
 strut((-36,y,48),(-30,y,55.5),1.21,1.64,ash,.31)
 box(-18,y,55.52,29,.87,.95,al,.18)
for x in [26.6,28.3]:
 pipe([(x,26,46),(x,31,54),(x,54,54),(x,62,51),(x,77,51),(x,81,44)],.55,ash if x<27 else cu)
 for yy in [34,41,52]:line((x,yy,54),(x,yy+.74,54),.84,iron,12)
g.end('管井 / 拆装过的隔热板与支路',.057)
for k in [cu,al]:
 P=M[k].node_tree.nodes['Principled BSDF'].inputs
 P['Metallic'].default_value=.34 if k==cu else .45
 P['Specular IOR Level'].default_value=.21
# Maintain the 4 s reveal across the spine, with clearance for both outer shoulders
cam=cams[1]
for f in range(83,183):
 u=(f-85)/95;t=u+.075*sin(pi*u)
 a=V((286,-566,285)).lerp(V((514,-476,385)),t);target=V((0,38,32)).lerp(V((0,102,45)),t)
 cam.location=a;cam.rotation_quaternion=(target-a).to_track_quat('-Z','Y');cam.data.dof.focus_distance=(target-a).length
 cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_quaternion',frame=f);cam.data.dof.keyframe_insert('focus_distance',frame=f)
