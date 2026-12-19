# Separate pressure skins and asymmetric fairings over the old spar.
stations=[(-31,23,14,24,16,4),(2,30,16,33,24,7),(42,37,17,46,25,8),(76,43,15,58,24,7),(105,41,15,59,24,8),(127,38,14,53,22,6),(184,33,12,47,21,6),(228,29,10,42,18,5),(269,23,8,33,15,4),(288,17,6,23,12,4),(301,9,3,12,7,2)]
def station(y):
 for r,t in zip(stations,stations[1:]):
  if y<=t[0]+.0001:return [a+(c-a)*(y-r[0])/(t[0]-r[0]) for a,c in zip(r[1:],t[1:])]
def skinpoint(k,u,y,h=0):
 x,z,w,d,c=station(y);row=rect(w,d,c)
 a=V(row[k]);b1=V(row[(k+1)%8]);dir=b1-a;normal=V((dir.y,-dir.x)).normalized()
 p=a.lerp(b1,u)+normal*h
 return V((sg*(x+p.x),y,z+p.y))
def strip(k,y1,y2,a,b1,c,d,m,th=.54,base=-.11,angle=0,tail=0):
 def row(t):
  y=y1+(y2-y1)*t
  def pt(side,z):
   u=(a+(c-a)*t) if side==0 else (b1+(d-b1)*t)
   return skinpoint(k,u,min(301,max(-31,y+(angle*(1-t)+tail*t)*(side-.5))),z)
  return [pt(0,base),pt(1,base),pt(1,th),pt(0,th)]
 times=[0,1]+[(r[0]-y1)/(y2-y1) for r in stations if y1+.35<r[0]<y2-.35]
 loft([row(t) for t in sorted(times)],m)
def inset(k,u,v,y1,y2,m,z=.53,h=.14):strip(k,y1,y2,u,v,u,v,m,z+h,z-.042)
def top(y,x,height=0):
 xc,z,w,d,c=station(y);return V((sg*x,y,z+d*.5+height))
def plate(x,y,w,l,h,m,rad=.2,z=.59):
 center=top(y,x,z);normal=(top(y+.35,x)-top(y-.35,x)).normalized()
 rim(center,X*w,normal*l,X.cross(normal)*h,m,rad)
def latch(x,y,z):
 for a in [-1,1]:
  p=top(y,x+a*.62,z);rod(p-Z*.21,p+Z*.062,.152,alu,8)
 plate(x,y,.85,.28,.1,ink,.05,z)
for sg,lr in [(1,'右'),(-1,'左')]:
 hull([(y,sg*x,z,w,h,c) for y,x,z,w,h,c in stations],iron)
 for k in (0,1,2,3,5,6,7):
  cuts={0:[-31,21,61,118,163,235,284,301],1:[-31,30,70,109,133,186,253,278,301],2:[-31,9,47,74,95,126,176,194,228,268,291,301],3:[-31,4,37,75,106,146,156,207,245,267,287,301],5:[-31,31,72,114,165,223,271,292,301],6:[-31,30,73,81,130,151,202,226,255,283,301],7:[-31,18,54,114,163,211,276,301]}[k]
  for i,(y,t) in enumerate(zip(cuts,cuts[1:])):
   color=C([ash,ice,ceramic,ash]) if k==3 else C([slate,graph,iron,slate])
   if k==3 and i in (6,10):color=dusk
   strip(k,y+.14,t-.14,.012,.988,.012,.988,color,U(.43,.55))
   if k in (2,3,5,6) and t-y>14:
    a0=U(.12,.31);n=y+U(2,5)
    inset(k,a0,a0+.37,n,n+U(3.7,6.2),ink,.48,.15)
    for j in range(4):inset(k,a0+.045,a0+.325,n+.33+j*.77,n+.65+j*.77,C([alu,slate,graph]),.60,.2)
    if i%2:inset(k,.81,.87,n+3,t-1.91,brass,.52,.13)
    for u in (.14,.82):
     for o in (y+.81,t-.81):inset(k,u,u+.052,o,o+.38,alu,.49,.16)
 end(lr+'   /   连续弧面与侧颊',.072,fore)
 # angular field breaks carry a continuous ochre seam and swept vermilion
 for i,(y,t) in enumerate(zip([-30.8,5,43,76,105,127,184,228,269,288],[5,43,76,105,127,184,228,269,288,300.9])):
  strip(4,y+.06,t-.06,.005,.995,.005,.995,graph,.25,-.13)
 fields=[(-30.6,16,.35,.55), (16,48,.55,.31),(48,91,.31,.51),(91,127,.51,.66),(127,173,.66,.47),(173,218,.47,.63),(218,265,.63,.41),(265,287,.41,.5),(287,300.8,.5,.5)]
 for i,(y,t,u,v) in enumerate(fields):
  a0=.008;f=.992
  if i in (0,7,8):strip(4,y+.13,t-.13,a0,f,a0,f,ash if i==0 else ceramic,.72,.16)
  else:
   strip(4,y+.12,t-.12,a0,u-.004,a0,v-.004,[ice,ash,ceramic,ice,ash,ceramic,ice][i],.68,.15)
   strip(4,y+.13,t-.13,u+.006,f,v+.006,f,[slate,ice,ash,slate,ceramic,ash,ash][i],.59,.15)
 # longitudinal inlay on bevel and narrow pin-line that turns down over the plate
 for k,ys,ye,lo,hi,m in [(3,54,115,.64,.99,dusk),(3,78,114,.67,.73,gold),(3,131,201,.48,.97,oxide),(3,200.8,235,.48,.97,oxide),(3,234.9,253,.48,.97,faded),(3,257,262,.47,.975,pearl),(3,131,195,.32,.37,pearl),(3,195,253,.32,.37,pearl),(2,183,207,.065,.146,bronze)]:
  inset(k,lo,hi,ys,ye,m,.5,.16)
 strip(4,129,186,.01,.32,.01,.178,oxide,.84,.55,4,-1)
 strip(4,186,252,.01,.178,.01,.054,oxide,.84,.56,-1,-2.8)
 strip(4,128,184,.335,.35,.195,.21,pearl,.85,.56,3,-.5)
 strip(4,184,251,.195,.21,.078,.092,pearl,.85,.56,-.5,-2.5)
 for y,h in [(100,4.6),(107.4,1.28),(111.3,1.26)]:
  strip(4,y,y+h,.006,.42,.006,.42,gold if h>2 else pearl,.84,.56,6,6)
  strip(3,y-5,y+h-5,.033,.99,.033,.99,gold if h>2 else pearl,.72,.42,4,4)
 end(lr+'   /   扫掠式识别漆与复合盾',.034,fore)
 # raised casing in the inboard channel
 def rail(table,m):
  return hull([(y,x*sg,z,w,h,c) for y,x,z,w,h,c in table],m)
 rail([(36,17,25,11,10,3),(64,23,29,19,15,5),(89,25,30,21,17,5),(138,22,27,19,15,4),(164,20,25,18,12,4),(207,17,22,13,11,3),(252,13,18,11,9,2),(275,11,14,6,6,2)],ink)
 rail([(46,16,30,6,5,1.4),(73,21,35,14,13,3.5),(91,20,36,14,13,3.7),(104,20,35,14,13,3),(142,17,31,11,9,2.8),(175,16,27,6,6,2)],dusk)
 rail([(76,32,29,8,8,2.4),(94,33,30,11,12,3),(119,30,28,12,10,3),(158,27,26,11,9,3),(186,24,24,10,8,2.5),(220,21,21,9,7,2),(239,19,19,6,6,1.4)],slate)
 rail([(146,18,26,10,8,2),(178,15,27,11,10,3),(214,13,25,9,10,2),(259,11,21,7,9,2),(277,10,18,5,6,1.4)],iron)
 if rev<7:rail([(63,19,38,6,3,1),(84,20,41,9,4,1),(99,20,40,8,4,1),(140,17,35,6,3,1),(162,16,31,2,2,.5)],oxide)
 if rev<7:rail([(174,14,30,4,4,1),(211,13,29,6,4,.8),(248,11,26,4,3,.6),(273,10,21,2,2,.55)],faded)
 for x,y,z,w,h in [(21,104,33,7,6),(14,166,28,8,6),(10,251,21,4,4)]:
  for j in range(3):
   xx=sg*(x+.22*j)
   if rev<6:strut((xx,y+j*1.5,z-1.1),(xx-.9*sg,y+j*1.5+.02,z+h+.12),w,.77,graph,.22)
 end(lr+'   /   纵脊与朱砂护套',.104,fore)
 # recessed runner between the two casings
 for x0,z0,r,m in [(0,0,1.14,brass),(2.42,-.26,.69,alu),(-1.9,.49,.47,bronze)]:
  pts=[(sg*(x+x0),y,z+z0) for x,y,z in [(29,74,34),(28,102,35.5),(24,141,31.5),(21,169,30),(18,206,26.5),(14,241,22.1),(12,266,17)]]
  tube(pts,r,m,16)
  for i,(a,b1) in enumerate(zip(pts,pts[1:])):
   for t in [U(.18,.32),.71,.78]:
    p=V(a).lerp(V(b1),t);u=(V(b1)-V(a)).normalized()
    rod(p-u*.5,p+u*.5,r*1.36,ink,16)
    if x0==0:rod(p-u*.29,p+u*.29,r*1.41,slate,16);rod(p-Z*7,p-Z*.4,.67,graph,8)
 for j in range(0 if rev>=7 else 4):
  y=77+j*4.04
  box(sg*20,y,43.22,4.25,2.66,.58,iron,.42)
  for l in [-1,0,1]:box(sg*20,y+l*.68,43.61,3.7,.43,.32,brass,.08)
 for y,x,l,w in ([(56,38,17,11),(94,49,10,10),(126,45,9,6),(158,38,22,8),(202,27.4,8,3.8),(238,26,12,6),(264,21,6,5)] if sg==1 else [(55,39,14,11),(89,45,12,8),(123,39,11,9),(151,38,8,8),(182,36,18,7),(231,28,12,4),(262,21,6,5)]):
  plate(x,y,w,l,.31,ink,1.2)
  plate(x,y,w-.86,l-.94,.34,C([slate,ceramic,iron]),.86,.89)
  if l>11:
   for j in range(ceil((l-3)/1.22)):
    plate(x,y-l*.5+1.63+1.19*j,w-2.05,.69,.37,C([graph,slate,brass]),.18,1.19)
  else:
   for t in [-1,1]:latch(x,y+t*(l/2-1.32),1.24)
 for y,x in [(132,52),(151,48),(176,43),(213,37),(243,31),(267,24)]:
  for j in range(3):plate(x+j*.55,y,.32,2.85,.18,ink,.07,.87)
  latch(x-2.12,y,.84)
 for y,x in [(67,47),(120,53),(184,39),(242,29),(280,18)]:
  for j in range(27):
   p=top(y+U(-1.65,1.65),x+U(-1.74,2.24),.7)
   strut(p,p+Y*U(.34,2.19)+X*U(-.18,.22)-Z*.092,.058,.052,C([slate,brass,graph]))
 end(lr+'   /   内槽与舱盖',.032,fore)
 # inset hull number on an individual enamel field
 y=195.6 if sg==1 else 201.9;x=37.8 if sg==1 else 34.3
 if sg==1:y=199.6;x=36.2
 if sg==-1:y=207.5;x=34.6
 p=top(y,x,.845);v=(top(y+1,x)-top(y-1,x)).normalized()
 if rev<6:rim(p,X*11.8,v*14.62,X.cross(v)*.14,dusk,1.1)
 else:
  p=top(y,x,.71)
  rim(p,X*10.6,v*14.41,X.cross(v)*.043,ash,.32)
 word('24',p+X.cross(v)*(.16 if rev<6 else .058),9.28,pearl if rev<6 else ink,v*sg,-X*sg,fore)
 end(lr+'   /   舰号底漆',.026,fore)
# A broken ribbed trough set down in the central negative space
hull([(34,0,24,21,14,4),(58,0,26,20,20,4),(101,0,22,16,15,3),(158,0,17,13,10,3),(220,0,12.5,9,7,2),(262,0,10,6.5,7,2)],graph)
for sg in (-1,1):
 tube([(sg*6.4,51,34),(sg*5.1,97,30.7),(sg*4.1,152,23),(sg*3.2,213,17),(sg*2.18,257,12)],.86,brass,14)
 for y,z in [(73,33.5),(78,33),(109,28.8),(144,24.6),(149,23.94),(188,20.2),(212,17.4),(236,14.7)]:
  box(sg*(7-y*.018),y,z-.48,2.58,2,3.2,iron,.34)
  box(sg*(7-y*.018),y,z+1.26,1.74,1.1,.31,bronze,.16)
for y,z,k in [(64,36,17),(119,27.7,12),(176,21,9),(228,15.38,7)]:
 box(0,y,z-.46,k,7,3.2,ink,1.15)
 for i in range(3):box(0,y-2+i*1.83,z+1.21,k*.88,1,.46,slate,.28)
end('中槽   /   暗色分段护脊',.062,fore)
