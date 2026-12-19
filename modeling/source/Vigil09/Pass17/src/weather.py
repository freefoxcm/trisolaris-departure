# Sidewall equipment is referenced to a real tangent plane, with raised surrounds,
# inset handles and scuffs concentrated near the moving parts.
def stencil(body,p,q,v,size,m):
 f=b.data.curves.new('舱壁喷字','FONT');f.body=body;f.size=size;f.align_x='CENTER';f.align_y='CENTER';f.extrude=.004;f.resolution_u=4;f.space_character=1.12
 f.materials.append(m);o=obj('标记   /   '+body,f,hab);o.location=p
 o.rotation_euler=Matrix((q,v,q.cross(v))).transposed().to_euler()
def ref(p0,q0,v0):
 global p,q,v,n
 p=V(p0);q=V(q0).normalized();v=V(v0).normalized();n=q.cross(v).normalized()
def loc(x,y,z):return p+q*x+v*y+n*z
def recton(x,y,z,w,h,t,m,c=.08):rim(loc(x,y,z),q*w,v*h,n*t,m,c)
def conduit(way,r,m):tube([loc(*pt) for pt in way],r,m,10)
def rivet(x,y,z,r=.09):
 rod(loc(x,y,z-.13),loc(x,y,z+.025),r*1.38,seam,12)
 rod(loc(x,y,z+.016),loc(x,y,z+.083),r,silver,6)
def suit(x,y,w,h,level):
 recton(x,y,level-.46,w,h,.571,seal,.34)
 recton(x,y,level+.072,w-.2,h-.23,.166,side,.29)
 recton(x,y,level+.23,w-.42,h-.52,.073,field,.25)
 for k in [-1,1]:
  recton(x+k*(w*.5-.41),y,level+.28,.23,h*.35,.125,matt)
  for l in [-1,1]:rivet(x+k*(w*.5-.39),y+l*(h*.5-.44),level+.33,.067)
def scrape(x,y,w,h,z,amount):
 for _ in range(amount):
  a=x+U(-w*.5,w*.5);d=y+U(-h*.5,h*.5)
  recton(a,d,z,U(.014,.111),U(.034,.34),.014,C([side,field,slate,alu,seam]),.007)
for sg in [-1,1]:
 ref((sg*27.4,-132,53.28),Y*sg,(-sg*6,0,10.66))
 recton(0,3.63,.4,12.37,.116,.113,seam,.031)
 recton(0,3.76,.437,12.17,.071,.092,brass,.027)
 recton(.17,6.18,.411,11.14,4.61,.228,steel,.37)
 recton(.17,6.18,.62,10.83,4.39,.08,side,.34)
 stencil('C  /  04' if sg<0 else 'C  /  05',loc(-.97,6.32,.714),q,v,2.51,ice)
 stencil('UPPER GALLERY',loc(-1.08,4.92,.714),q,v,.47,ice)
 recton(4.01,6.24,.69,.88,3.31,.052,amber)
 for j in range(6):recton(4,5.38+j*.29,.746,1.05,.066,.026,side,.012)
 scrape(3.95,6.25,.86,3.26,.743,37)
 for k in [-1,1]:
  for l in [-1,1]:rivet(.17+k*5.06,6.23+l*1.79,.719)
 for k in range(4):
  x=-4.61+3.16*k
  recton(x,2,.412,2.99,1.64,.151,matt,.18)
  recton(x,2,.534,2.75,1.42,.113,side,.141)
  recton(x,2.34,.646,1.5,.25,.04,graph,.04)
  rivet(x-.83,1.67,.667,.066)
 for l in [-1,1]:
  for k in range(2):
   x=l*(5.08+k*.33)
   conduit([(x,3.3,.39),(x,2.95,.72),(x,.96,.74),(x-.38*l,.49,.739),(x-.39*l,-.2,-.15)],.107,bronze if k else brass)
 recton(0,9.04,.427,10.36,2.23,.2,graph,.31)
 for i in range(4):
  recton(0,8.29+.47*i,.58,9.89,.218,.254,slate,.08)
 for i in [-1,1]:recton(i*3.033,9.04,.61,.123,2.14,.266,matt,.04)
 for y in [1.56,7.72,10.69]:
  scrape(0,y,9.1,.23,.43,30)
 ref((sg*27.4,-160,53.28),Y*sg,(-sg*6,0,10.66))
 suit(.41,4.12,5.92,5.61,.4)
 recton(-.28,4.54,.701,3.36,1.11,.071,matt,.18)
 stencil('E-7' if sg<0 else 'E-8',loc(-.34,4.59,.795),q,v,.94,ice)
 for i in range(3):
  recton(-2.47+i*2.44,8.84,.529,2.12,1.43,.219,graph,.12)
  recton(-2.47+i*2.44,8.81,.731,1.78,1.01,.085,glass,.14)
  recton(-2.47+i*2.44,9.06,.813,1.49,.112,.029,W[2] if i==1 else steel,.029)
 for i in range(3):
  x=-3.84+i*.379
  conduit([(x,-.4,-.19),(x,.46,.82),(x,6.48,.766),(x+.54,7.31,.72),(x+.57,7.7,.274)],.138,brass if i==1 else graph)
 recton(-3.45,3.88,.71,1.64,.386,.33,slate)
 recton(-3.45,5.98,.71,1.62,.282,.33,slate)
 # Upper run of conduits above the gallery, nested into the canted cheek.
 for j,r in enumerate([.25,.16,.094]):
  x=sg*(22.81-.28*j);z=62.44+.55*j
  tube([(sg*21.85,-162,z-4.83),(x,-152.4,z-.97),(x,-149,z),(x,-127,z),(sg*22.84,-123,z-1.11),(sg*22.36,-122,z-2.31)],r,[graph,brass,slate][j])
 for y in [-151,-143.66,-125.54]:
  strut((sg*23.64,y,61.46),(sg*21.72,y,64.42),.666,.916,side,.108)
  rod((sg*22,y,63.23),(sg*23.15,y,63.76),.135,alu,8)
 # Uneven scuffs on top of gallery plates and near the open doorway.
 ref((sg*28,-147,52.212),X,Y)
 for yy in ([-2,8,-16] if sg<0 else [-6,28]):
  scrape(0,yy,2.74,4.45,.018,85)
end('栈桥   /   检修面板、喷字和使用痕迹',.006,hab)
# Inner window mullions and the front lip are visible even against black space.
for k in [2,3,4,5,6]:
 q0=wall(gl,k)
 for u in [.09,.55,.82]:
  pad(q0,u-.017,.099,u+.023,.145,.23,slate,-.17)
  pad(q0,u-.009,.112,u+.008,.124,.241,ice,.221)
 # A slender contact line under the glazing.
 for h,r,m in [(-.278,.084,seal),(-.325,.041,silver)]:
  rod(plane(*q0,0,h,1.51),plane(*q0,1,h,1.51),r,m,10)
for sg in [-1,1]:
 for j in range(2):
  x=sg*(8.96+j*.76)
  tube([(x,-89.2,50.05),(x,-91.6,53.99),(x,-96,58.96),(x,-101.1,66.72)],.245,slate if j else brass,12)
 ref((sg*16,-95,51),Y*sg,(-sg*5,0,14))
 # Graceful curved return at the base of the superstructure.
 for j in range(2):
  x=sg*(16.43+j*.57)
  tube([(x,-93.8,51.72),(x,-97.76,54.52),(x,-102.56,62.36),(x,-105.9,65.23)],.163,graph,12)
# Dense, offset maintenance strip on the mast. A step ladder stops at the upper collar.
for sg in [-1,1]:
 ref((sg*4.41,-145.49,79.44),Y*sg,(-sg*2.62,0,11.96))
 recton(0,2.86,-.91,8.51,5.63,1.228,graph,.581)
 recton(0,2.86,.23,8.22,5.32,.28,slate,.5)
 recton(-1.51,2.84,.47,4.35,4.61,.21,steel,.331)
 recton(-1.51,2.84,.66,3.87,4.03,.112,graph,.26)
 recton(-1.51,2.84,.75,3.49,3.74,.072,side,.226)
 for xx in [-2.98,-.105]:
  for yy in [1.36,4.21]:rivet(xx,yy,.832,.056)
 recton(2.29,2.66,.35,2.51,3.82,.31,dark,.28)
 for j in range(7):
  recton(2.29,1.18+j*.471,.641,2.17,.22,.273,slate,.06)
 recton(.6,5.35,.372,5.49,.261,.21,brass,.066)
 for i in (0,1):
  x=(4.73+i*.39)*sg
  conduit([(x,-1.49,-.45),(x,-.91,.63),(x,4.6,.53),(x-.28*sg,5.83,.49),(x-2.41*sg,8.21,.31),(x-2.41*sg,11.15,-.19)],.14 if i else .19,brass if i else graph)
 for y in [1,3.69]:
  recton(4.92*sg,y,.064,1.49,.366,.817,matt)
  rivet(5.31*sg,y,.882)
 recton(1*sg,7.76,-.61,3.95,3.69,.867,side,.51)
 recton(1*sg,7.76,.231,3.62,3.42,.123,steel,.38)
 recton(1*sg,8.57,.341,3.15,.426,.084,matt)
 recton(1*sg,8.57,.412,1.88,.211,.061,brass)
 stencil('24',loc(1*sg,7.15,.37),q,v,1.71,ice)
 if sg<0:
  for dx in [-.57,.57]:
   conduit([(-4.7+dx,-1.52,-.41),(-4.7+dx,-1,.82),(-4.7+dx,5.28,.91),(-4.7+dx,5.94,.12)],.079,alu)
  for j in range(14):recton(-4.7,-.58+.443*j,.771,1.16,.102,.147,slate,.036)
 scrape(-1.31,2.6,3.25,2.92,.828,43)
# A roof access trunk and worn approach markings to the ladder.
ref((0,-130,78.355),X,Y)
suit(-5.2,-4,5.23,6.61,.014)
for j in [-1,1]:
 for dx in (4.85,5.43):
  conduit([(dx*j,-13,-.53),(dx*j,-12,.38),(dx*j,-9.49,.31),(dx*j,-8,-.38)],.164,graph if dx>5 else brass)
for yy in [-11.23,-9.51]:
 recton(-5.2,yy,.08,1.47,.39,.53,slate)
recton(-5.19,-4,.321,2.61,.75,.041,graph)
stencil('H  04',loc(-5.19,-4,.388),X,Y,.69,ice)
scrape(0,5.81,1.28,4.51,.043,36)
ref((0,-128,76.69),X,Y)
for x,y in [(-15,-137),(-15,-130),(15,-125)]:
 for ix in (-1,1):
  for iy in (-1,1):rivet(x+ix*1.52,y+128+iy*2.4,.253,.074)
 scrape(x,y+128,3.69,5.42,.234,32)
end('桅座   /   侧罩、爬梯和梯下设备舱',.009,hab)
