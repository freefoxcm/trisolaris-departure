# y, inner sheer, outer knuckle, deck, underside, bevel breadth
stations=[(-24,10,36,21,6,6),(8,12,47,27,6,9),(45,14,58,29,5,12),(69,14,71,27,4,16),(94,14.5,74,26.5,4,15),(116,14,68,25,4,13),(153,13.6,60,23.5,4,11),(209,13,53.4,21.5,3,10),(256,12.8,47.5,19,2,8),(286,12,41.1,16.9,1,7),(299,10,34,14.1,.4,5.7),(311,7,21,10.4,-.3,3.9),(316,6,16.4,8.7,-1,2.82)]
def interp(rows,y):
 for row,nextrow in zip(rows,rows[1:]):
  if y<=nextrow[0]+.0001:
   return tuple(a+(c-a)*(y-row[0])/(nextrow[0]-row[0]) for a,c in zip(row[1:],nextrow[1:]))
 return rows[-1][1:]
def section(y):
 a,c,z,h,e=interp(stations,y)
 l=min(4.9,(z-h)*.29)
 return [V((x,k)) for x,k in [(a+2,h),(c-4,h),(c,h+2.46),(c,z-l),(c-e,z),(a+l,z+.52),(a,z-2.62),(a,h+1.7)]]
def point(y,k,u,d):
 q=section(y);a=q[k];c=q[(k+1)%8];normal=V((c.y-a.y,a.x-c.x)).normalized()
 p=a.lerp(c,u)+d*normal
 return V((sg*p.x,y,p.y))
def shape(k,y,t,u,v,m,dep=.64,base=-.16,sl=0,sr=0,lo=None,hi=None):
 lo=u if lo==None else lo;hi=v if hi==None else hi
 def row(y0):
  f=(y0-y)/(t-y)
  def pos(j,h):
   a=(v*(1-f)+hi*f) if j else (u*(1-f)+lo*f)
   return point(y0+(j-.5)*(sl*(1-f)+sr*f),k,a,h)
  return [pos(0,base),pos(1,base),pos(1,dep),pos(0,dep)]
 loft([row(k0) for k0 in [y]+[r[0] for r in stations if y+.28<r[0]<t-.28]+[t]],m)
def deck(x,y,h):
 i,o,z,bo,e=interp(stations,y)
 return V((x*sg,y,z+(.52*(o-e-x)/max(1,o-e-i-min(4.9,.29*(z-bo))))+h))
def pad(x,y,w,l,m,h=.25,pos=.81,ch=.23):
 p=deck(x,y,pos);a=(deck(x,y+.1,pos)-p).normalized();u=(deck(x+.1,y,pos)-p).normalized()*sg
 rim(p,u*w,a*l,u.cross(a).normalized()*h,m,ch)
def lid(x,y,w,l,which):
 pad(x,y,w,l,ink,.33,.52,min(.95,w*.19))
 pad(x,y,w-.48,l-.51,C([ash,ceramic,slate,ice]),.22,.83,.61)
 if which:
  pad(x,y,w*.72,l*.81,pit,.12,1.03,.28)
  for j in range(max(3,round(l*.71))):
   k=max(3,round(l*.71));pad(x,y-l*.4+(j+.5)*l*.8/k,w*.679,l*.53/k,slate if j%4 else iron,.3,1.12,.109)
 else:
  for t in (-1,1):
   pad(x,y+t*(l*.5-.81),w*.49,.49,iron,.131,1.03,.078)
   pad(x,y+t*(l*.5-.81),w*.28,.18,brass,.18,1.08,.046)
# Move the highest old conduit runs down into the new well.
for o in list(root.children):
 if o.name.startswith('04   /'):
  for vtx in o.data.vertices:
   x,y,z=vtx.co
   if y>58:vtx.co.z-=max(0,(z-6)*.67)*min(1,(y-58)/42)
  o.data.update()
# A dark trough, recessed into the centre; edges run forward beyond the floor.
hull([(46,0,20,38,12,4),(77,0,11,39,10,3),(120,0,5.7,38,7,2),(210,0,3,34,8,3),(252,0,2,33,9,3),(296,0,-.15,28,9,3),(309,0,-2,26,6.7,2)],pit)
hull([(51,0,29,23,6,2),(78,0,17,21,7,2),(104,0,12.1,17,5,1.3),(148,0,9.2,14,4.9,1.1),(176,0,7.8,11,4,1.2)],graph)
hull([(268,0,-9,49,10,3.3),(290,0,-8.5,53,11,3.9),(305,0,-6,43,10,3),(314,0,-5,27,6,2),(316,0,-4,12,4,1.3)],graph)
end('下沉纵槽   /   内胆与下颌',.148,fore)
signal=flare('蓝白位置灯',(.075,.515,1),3.7)
ochre=mat('琥珀标线',(.75,.405,.064),.51,.37)
wash=mat('淡色隔热漆',(.375,.395,.403),.29,.49)
for sg,lr in [(-1,'左'),(1,'右')]:
 loft([[V((sg*q.x,y,q.y)) for q in section(y)] for y,*_ in stations],graph)
 for k,cuts,pal in [(0,[7,68,115,142,190,254,289,313],[graph,iron,slate]),(1,[2,40,73,129,201,255,285,310],[slate,graph]),(2,[7,43,60,77,96,129,147,175,213,227,261,280,293,310],[graph,slate,ash]),(3,[17,43,60,94,107,152,218,253,284,298,311],[ceramic,ice,wash]),(5,[11,48,78,108,132,172,204,248,278,294,311],[slate,ash,slate]),(6,[2,35,82,104,120,138,158,193,230,255,270,292,306],[iron,graph,dusk]),(7,[36,82,105,164,210,267,302],[ink,graph])]:
  cuts=[-24]+cuts+[316]
  for j,(y,t) in enumerate(zip(cuts,cuts[1:])):
   shape(k,y+.091,t-.091,.013,.987,C(pal),U(.45,.59))
   if k==2 and t-y>12:
    shape(2,y+1.29,t-1.09,.39,.74,iron if j%3!=2 else slate,.716,.41)
    for z0 in range(int(y+3),int(t-2),6):
     shape(2,z0,z0+U(1.8,4.25),.48,.55,C([slate,ink,brass]),.875,.65)
   if k in (3,6) and t-y>13:
    for u in (.12,.84):
     for d in [y+.75,t-1.16]:
      shape(k,d,d+.41,u,u+.049,C([iron,brass,ash]),.711,.44)
 end(lr+'舷   /   楔形主壳',.069,fore)
 # swept panel boundaries, differing replacement histories
 breaks=[(-23.7,0,.53),(7,-1.2,.42),(44,-5,.54),(69,1.61,.651),(94,3.7,.48),(117,3.6,.412),(155,-3,.27),(205,-1,.376),(256,1.2,.43),(285,2,.64),(298,0,.35),(310,0,.44),(315.98,0,.54)]
 for j,((y,u,k),(t,v,h)) in enumerate(zip(breaks,breaks[1:])):
  if j in (0,2,9,10,11):shape(4,y+.12,t-.12,.004,.997,ash if j in (0,2) else ceramic,.727,-.17,u,v)
  else:
   shape(4,y+.12+u*(k-1)/2,t-.12+v*(h-1)/2,.004,k-.004,C([ice,ceramic,ash]),.73,-.18,u*k,v*h,.004,h-.004)
   shape(4,y+.12+u*k/2,t-.12+v*h/2,k+.004,.998,C([ash,ceramic,ash]),.74,-.18,u*(1-k),v*(1-h),h+.004,.998)
 # narrow paired amber stripes and swept dark fascia
 for k,a0,a1 in [(4,.017,.68),(3,.003,.994),(2,.44,.99)]:
  off={4:0,3:-3.52,2:-6.74}[k]
  for yy,w,m in [(104,4.79,ochre),(111,1.26,gold)]:
   shape(k,yy+off,yy+off+w,a0,a1,m,.893,.5,3.4,3.4)
 shape(4,17,69,.09,.63,dusk,.83,.58,-3.2,4.3,.18,.35)
 shape(4,69,88,.18,.35,dusk,.83,.58,4.3,-1,.14,.185)
 for y,t in [(37,65),(70,104),(117,148),(149,210),(211,252),(253,279),(280,293)]:
  shape(3,y,t,.58,.601,iron,.695,.42)
  shape(3,y,t,.626,.647,brass,.687,.46)
 # gold piping follows return at the slot tip
 for y,t in [(9,56),(56.16,99),(99.25,155),(155.1,220),(220.15,282),(282.2,296),(296.12,308),(308.17,315.5)]:
  shape(5,y,t,.62,.83,ochre,.777,.423)
  shape(4,y,t,.928,.949,brass,.855,.611)
 shape(4,286,305,.841,.914,ochre,.896,.71,1.46,.41,.612,.723)
 shape(4,304.91,309,.612,.723,ochre,.896,.71,.41,.17,.552,.673)
 shape(3,157,192,.736,.788,oxide,.72,.48)
 for yy in (154,195):shape(3,yy,yy+.87,.7,.947,iron,.78,.4)
 end(lr+'舷   /   金色回折线和肩甲',.032,fore)
 # Long embedded dark bevel, yawed inset ribs and paired copper rails below deck
 for y1,y2 in [(51,74),(77,109),(110,124),(126,175),(177,230),(232,278),(279,300)]:
  shape(6,y1,y2,.085,.92,ink,.84,.32)
  shape(6,y1+.4,y2-.51,.151,.242,brass,1.18,.78)
  shape(6,y1+.41,y2-.54,.711,.797,iron,1.27,.78)
  for j in range(ceil((y2-y1)/3.85)):
   y=y1+1.12+j*(y2-y1)/ceil((y2-y1)/3.85)
   shape(6,y,y+.87,.219,.771,C([graph,slate,graph]),1.44,.69,.11,.12)
 for y1,y2 in [(165,186),(225,242),(255,283)]:
  x,z=interp(stations,y1)[0],interp(stations,y1)[2]
  for y in [y1+.54,y1+1.71,y2-.99]:
   h=interp(stations,y)[2];a=V((sg*(x+1.38),y,h-1.82));p=V((sg*(x-2),y+1.01,h+.26))
   strut(a,p,1.16,1.31,iron,.16);strut(p,p-Z*3.36,.84,1.18,brass,.21)
   if y>200:box(p.x,p.y,p.z+.33,1.17,1,.49,ochre,.074)
 # aft half of the groove has short, exposed service runs, forward half remains hollow
 for x,r,k in [(4.3,1.62,slate),(7.3,.86,brass),(9.5,.64,alu)]:
  pts=[V((x*sg,y,z)) for y,z in [(43,27),(69,23),(86,17.9),(109,15.77),(141,13.14),(151,11.61),(155,7)]]
  tube(pts,r,k,16)
  for a1,a2 in zip(pts,pts[1:]):
   for j in [.16,.85]:
    p=a1.lerp(a2,j);rod(p-Y*.61,p+Y*.61,r*1.31,iron,14)
 for y in [75,91,127,137]:
  z=interp([(69,23),(86,18),(109,15.77),(141,13.14)],y)[0]
  box(sg*6,y,z+1.4,8.6,2.32,1.9,graph,.38);box(sg*6,y,z+2.42,6.9,1.53,.67,slate,.24)
  box(sg*9.1,y,z+2.89,1.34,.73,.33,red,.09)
 end(lr+'舷   /   槽壁肋骨和露明管线',.045,fore)
 # flush servicing apertures
 for x,y,w,l,k in ([(31,35,9,12,1),(33,58,8,14,0),(57,82,6,9,1),(38,97,4,8,1),(25,127,5,11,0),(28,184,5,7,0),(37,212,4,6,1),(25,229,6,9,0),(30,265,4,5,1),(21,276,5,7,0),(18,298,3.2,5,0)] if sg>0 else [(30,34,7,10,1),(36,65,7,13,0),(56,78,6,9,1),(31,93,4,8,1),(26,121,6,7,0),(32,179,7,6,0),(22,206,4,8,1),(30,233,6,10,0),(24,265,4,6,1),(18,296,3.2,6,0)]):
  lid(x,y,w,l,k)
 for yy in [14,67,92,121,152,159,207,254,282,300]:
  a0,o,z,h,e=interp(stations,yy)
  for x in (a0+6.36,o-e-1.51):
   for off in (-.78,.78):
    pad(x,yy+off,1.28,.51,iron,.16,.71,.069)
    pad(x,yy+off,.57,.33,alu,.12,.83,.046)
 for y,reach in [(50,.69),(55.5,.63),(64,.68),(72,.75),(83,.66)]:
  q=point(y,4,reach,1.01);p=point(y,4,.969,1.11)
  strut(q,p,3.57,1.12,ink,.26);strut(q+Z*.38,p+Z*.39,2.46,1.34,slate,.21)
  for j in [-1,1]:
   a=q.lerp(p,.13 if j==1 else .82)
   rod(a+.63*Z,a+Z*1.21,.313,alu,8)
   for f in (.29,.43,.57,.71):
    d=q.lerp(p,f)
    box(d.x,d.y+j*.42,d.z+1.11,.32,.74,.275,graph,.081)
 for j in range(65):
  y=U(122,282);a,o,z,h,e=interp(stations,y);x=U(a+5,o-e-1.8)
  pad(x,y,U(.061,.26),U(.5,2.87),C([ceramic,slate,alu]),.11,.662,.021)
 # painted registration
 p=deck(41.8,134.1,.816);along=(deck(41.8,138,.81)-deck(41.8,136,.81)).normalized()
 # Registration is laid on the final reshaped surface.
 for j in range(3):pad(36+j*1.43,141,.66,3.21,brass,.143,.706,.074)
 end(lr+'舷   /   齐平舱盖、铭文和锁销',.028,fore)
 # folded nose shields, continuous waterline inset and position lights
 def same(table,m):hull([(y,sg*x,z,w,h,c) for y,x,z,w,h,c in table],m)
 same([(201,39,-1,25,7,2),(257,33,-1,26,8,2),(283,27,-2,28,8,2.7),(304,19,-2.5,26,8.4,3),(315,11,-2.2,15,7,2.2),(317,8,-2,9,5,1.5)],ink)
 same([(224,36,-9,25,7,2.6),(271,31,-8.8,28,8,2.4),(292,24,-8,26,7,2.1),(309,17,-6.9,17,6,1.76),(316,9,-5,11,4,1.21)],slate)
 same([(249,41,-6.6,9,4.3,1.3),(274,39,-6.75,11,3.5,1),(290,32,-6.35,10,4,1.3),(304,23,-5.44,10,4,1.2),(315,11,-4,8,3,.78)],ash)
 same([(304,16,3,18,5,1.3),(314,12,3,15,7,2.2),(318,8,2,10,6,2)],graph)
 same([(305,16,7,13,3,.77),(312,13,7.4,12,4,1.25),(317,10,5.6,9,3,.96),(318.6,8,4.5,6,2,.69)],ash)
 for j in range(25):
  y=224+j*2.91;xx=interp([(220,51.5),(257,46),(283,41),(297,34),(304,30)],y)[0]
  box(sg*xx,y,-1.7,1.83,2.48,3.71,iron,.38)
  if j in (2,7,11,12,16,17,19,21):box(sg*(xx+.984),y,-1.41,.32,1.68,.83,signal,.083)
 for x in [7,10.3]:
  box(sg*x,318.16,2,2.93,.67,2.08,pit,.24)
  box(sg*x,318.57,2.1,2.13,.27,.38,red,.06)
 end(lr+'舷   /   两级艏唇与蓝白航灯',.054,fore)
