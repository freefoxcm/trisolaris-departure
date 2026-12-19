random.seed(701)
# Duller iron oxide with irregular metal breakthroughs
for m in [oxide,faded]:
 t=m.node_tree;bs=t.nodes['Principled BSDF']
 ramp=next(n for n in t.nodes if n.type=='VALTORGB');e=ramp.color_ramp.elements
 for i in [2,3]:
  c=e[i].color;e[i].color=(c[0]*.71,c[1]*.84,c[2]*.9,1)
 bs.inputs['Metallic'].default_value=.35
# Shingles following the angled main spines, with fine butt joints
aft=[(46,16,30,6,5,1.4),(73,21,35,14,13,3.5),(91,20,36,14,13,3.7),(104,20,35,14,13,3),(142,17,31,11,9,2.8),(175,16,27,6,6,2)]
blade=[(146,18,26,10,8,2),(178,15,27,11,10,3),(214,13,25,9,10,2),(259,11,21,7,9,2),(277,10,18,5,6,1.4)]
shield=[(76,32,29,8,8,2.4),(94,33,30,11,12,3),(119,30,28,12,10,3),(158,27,26,11,9,3),(186,24,24,10,8,2.5),(220,21,21,9,7,2),(239,19,19,6,6,1.4)]
def dims(data,y):
 for a1,c1 in zip(data,data[1:]):
  if y<=c1[0]+.0001:return [z+(u-z)*(y-a1[0])/(c1[0]-a1[0]) for z,u in zip(a1[1:],c1[1:])]
def cover(data,y1,y2,th,m,j=1):
 rows=[]
 for y in [y1]+[r[0] for r in data if y1+.41<r[0]<y2-.41]+[y2]:
  x,z,w,h,c=dims(data,y);rows.append((y,sg*x,z+.085,w+th*2,h+th*2,c+th*.48))
 hull(rows,m)
def badge(data,y,lo,hi,m):
 x,z,w,h,c=dims(data,y);p=V((sg*x,y,z+h*.5))
 rim(p-Z*.18,X*max(w-2*c,.94),Y*lo,Z*hi,m,.18)
for sg in [-1,1]:
 for data,cuts in [(aft,[47,57,69,72,86,99,107,122,126,151,167]),(blade,[158,171,182,196,201,230,243,263,272,277]),(shield,[77,92,111,123,140,163,173,197,221,238])]:
  for i,(u,v) in enumerate(zip(cuts,cuts[1:])):
   cover(data,u+.146,v-.146,U(.29,.56),C([iron,dusk,graph,slate,iron]) if data!=shield else C([slate,graph,ash,graph]))
   if i in (2,5,7) and v-u>9:
    cover(data,v-2.38,v-1.01,.64,brass if i!=5 else ink)
   if data!=shield and v-u>9:
    x,z,w,h,c=dims(data,u+2.34)
    for j in [-1,1]:
     p=V((sg*x+j*(w*.5+.31),u+2.34,z))
     rim(p,Y*1.5,Z*(h-2*c)*.71,X*j*.36,ink,.14)
     for dz in [-.45,.45]:
      a1=p+Z*dz;rod(a1,a1+j*.47*X,.155,brass,8)
    if rev<7:badge(data,v-3.1,1.76,.96,iron)
 for data,y0,y1 in ([(aft,65,89),(blade,203,225),(shield,96,124)] if rev>=7 else [(aft,62,102),(aft,110,134),(blade,181,214),(blade,217,235),(blade,251,266),(shield,95,125)]):
  m=oxide if data!=shield else brass
  rs=[]
  for y in [y0,y0+2.8,(y0+y1)/2,y1-3,y1]:
   x,z,w,h,c=dims(data,y);w0=w-2*c
   width=w0*(.31 if y==y0 else .74 if y<y1-1 else .49)
   rs.append((y,sg*x,z+h/2+.73,max(width,1),.68,.235))
  hull(rs,m)
 for data,y in ([(aft,75),(blade,219),(shield,117)] if rev>=7 else [(aft,75),(aft,94),(aft,112),(aft,138),(blade,188),(blade,219),(blade,240),(shield,117),(shield,150)]):
  x,z,w,h,c=dims(data,y)
  x*=sg;z+=h*.5
  box(x,y,z+.83,w-2*c+.35,4.41,.96,ink,.38)
  for j in range(5):
   box(x,y-1.63+j*.797,z+1.39,w-2*c-.21,.44,.32,C([brass,slate,iron]),.14)
  if y in (75,138,219):
   for j in [-1,1]:
    strut((x+j*(w/2-c),y,z+1.02),(x+j*(w/2+.44),y,z-c),1.37,.86,slate,.14)
    strut((x+j*(w/2+.44),y,z-c),(x+j*(w/2+.44),y,z-h*.68),1.37,.86,graph,.14)
 for data in (aft,blade):
  for u,v in zip(data,data[1:]):
   if u[0]<55 or u[0]>255:continue
   for j in [-1,1]:
    p=V((sg*(u[1]+j*(u[3]*.5+.58)),u[0],u[2]+.48));q=V((sg*(v[1]+j*(v[3]*.5+.58)),v[0],v[2]+.48))
    rod(p,q,.31,brass if j==-1 else slate,10)
    for t in [.15,.22,.55,.88]:
     a=p.lerp(q,t);rod(a,a+(q-p).normalized()*.44,.52,graph,10)
 end(('右' if sg>0 else '左')+'   /   错缝扇甲与红釉',.057,fore)
 # Chamfered graphic inset with a dark amber recess
 def trim(profile,m):
  loft([[(sg*10+x,y,17.78+z) for x,z in rect(w,h,c)] for y,w,h,c in profile],m,True)
 trim([(270,7.1,8.11,2.2),(277,7.51,7.91,1.9),(281,6.84,7.13,1.47),(281,5.3,5.76,1.11),(277,4.69,5.22,1.46),(270,4.1,4.62,1.2)],graph)
 trim([(278.6,7.43,7.66,1.65),(279.3,7.44,7.61,1.74),(279.3,6.91,6.88,1.42),(278.6,6.8,6.74,1.47)],brass)
 trim([(280.94,6.66,6.98,1.57),(281.24,6.41,6.73,1.41),(281.26,5.82,6.12,1.26),(280.91,5.6,5.91,1.16)],slate)
 box(sg*10,277.15,17.78,4.86,.48,5.51,pit,.2)
 for j in range(4):
  box(sg*10,277.54,16.4+j*.93,4.61,.49,.38,C([iron,bronze,dusk]),.16)
 for i in [-1,1]:
  for j in [-1,1]:
   p=V((sg*10+i*2.54,281,17.78+j*1.74));rod(p,p+Y*.36,.116,alu,8)
 # New forefoot facets and recessed side breaks
 for y1,y2 in [(13,36),(65,88),(124,138),(172,198),(224,238),(264,283),(284,297)]:
  strip(2,y1,y2,.07,.93,.12,.9,iron,.87,.42)
  strip(2,y1+.43,y2-.48,.14,.87,.18,.83,slate,.98,.78)
  if y2-y1>14:
   inset(2,.41,.72,y1+2,y2-1.31,pit,.96,.21)
   for y in range(y1+3,y2-2,2):
    inset(2,.46,.68,y,y+1.38,C([slate,ink,brass]),1.12,.29)
 for y1,y2,xx,xt in [(94,118,56,53.5),(130,139,52,50.9),(165,187,48.2,45.3),(196,206,44.1,42.96),(216,243,41.46,36.54),(256,273,34.21,26.73)]:
  hull([(y1,sg*xx,-1.5,7,8,2),(y1+2,sg*(xx+.21),-1.1,8.8,9.3,2),(y2-2,sg*(xt+.46),-1.1,8.7,9,2),(y2,sg*xt,-1.5,7,7.65,1.72)],C([graph,slate,graph]))
  for j in [-1,1]:
   strut((sg*(xx+3.61),y1+1.4,-1.1+j*2.31),(sg*(xt+3.61),y2-1.4,-1.1+j*2.31),1.77,1.83,C([slate,graph,ash]),.38)
 for y in [108,161,169,209,254,273]:
  xc,z0,w,h,c=station(y)
  x=xc+w*.5-c-3.23
  for a0 in [-.58,.58]:
   plate(x+a0,y,1.2,3,.38,slate,.29,.75)
   plate(x+a0,y,.54,1.65,.21,ink,.13,1.12)
 for y,x in [(230,25),(262,24),(279,17),(283,15),(65,46),(102,51)]:
  for a0 in [-1,1]:
   plate(x+a0*2.11,y,1.62,3.44,.28,iron,.41,.68)
   latch(x+a0*2.11,y,1)

 # abrasions across painted high lines
 for i in range(97):
  y=U(132,250);xc,z0,w,h,c=station(y);u=U(.005,.29)
  dx=U(.005,.019);ln=U(.26,2.81)
  strip(4,y,y+ln,u,u+dx,u+.005,u+.005+dx,C([ash,iron,ceramic,slate]),.864,.63)
 end(('右' if sg>0 else '左')+'   /   内凹端盖、侧板与损耗',.021,fore)
# Dark inner baffles interrupt the cast light
for sg in [-1,1]:
 p=V((sg*50,-286,0))
 roundel(p,-Y,[(2.6,11.81),(5.3,10.43),(5.82,8.2),(3,7.25)],iron,72)
 roundel(p,-Y,[(4,8.6),(5,8.87),(5.51,8.35),(5,7.17),(3.4,6.9)],brass,72)
 rod(p-Y*3,p-Y*5.34,4.16,graph,48,2.78)
 for j in range(17):
  a=tau*j/17
  sector(p,a+.01,a+.35,[(1.98,12.28),(6.45,12.26),(6.1,10.66),(3,9.16)],C([soot,graph,ink,iron]))
 for j in range(13):
  a=tau*j/13;d=X*cos(a)+Z*sin(a);v=X*sin(a)-Z*cos(a)
  sector(p,a+.016,a+.464,[(14,21.03),(19.91,20.93),(20.3,18.96),(19.54,18.36),(17,19.7)],C([slate,iron,graph,iron,brass]))
  if j%3!=2:
   a0=p+d*19.92-Y*20.41
   rim(a0,v*3.15,d*1.1,-Y*.31,ink,.25)
   for t in [-1,1]:rod(a0+t*1.09*v,a0+t*1.09*v-Y*.49,.216,brass,8)
 for j in range(7):
  a=tau*j/7;d=X*cos(a)+Z*sin(a)
  light('唇缘反照',p+d*13-Y*20.96,p+d*18.9-Y*19,U(61,319),(.243,.47,.863),4.69,2.81)
for i in range(22):
 x=-19+i*1.8
 box(x,-292.27,-2.11,1.67,1.73,7.57,iron,.34)
 for sg in (-1,1):box(x,-293.56,-2.12+sg*2.56,1.26,.91,1.84,C([slate,ink,brass]),.21)
for sg in [-1,1]:
 for x0,x1 in [(-20,-12.5),(-12,1.3),(1.9,7.8),(8.2,20)]:
  box(.5*(x0+x1),-307.61,-2.1+sg*8.41,x1-x0,1.56,1.63,graph,.23)
  for x in [x0+.46,x1-.46]:rod((x,-308,-2.1+sg*8.42),(x,-308.63,-2.1+sg*8.42),.192,alu,8)
 box(sg*24.52,-307.62,-2,1.87,1.32,8.1,iron,.23)
 for z in [-4.6,-.12,.48]:box(sg*24.42,-308.47,z,1.46,.42,.41,brass)
 for x in [6,15]:
  p=V((sg*x,-309,1));light('折返间接光',p,p+V((.5,.5,5.88)),105,(.16,.39,.7),4,2)
for x in (-17,-9,9,17):
 y=-290
 strut((x,-299,10.26),(x,-283,16.71),1.6,1.6,iron,.29)
 for j in range(4):
  p=V((x,-296+3*j,12+1.21*j));rod(p-Z*.46,p+Z*.54,.41,brass,8)
end('推进舱   /   内层衬瓦、隔片与唇缘',.054,rear)
