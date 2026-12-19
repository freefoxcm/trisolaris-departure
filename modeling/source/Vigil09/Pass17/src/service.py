# Raked cheek cladding. Recess the exposed returns at the edges of the prior support.
random.seed(364)
for sg in [-1,1]:
 for i,(x,y,z,sl,span) in enumerate([(20.02,-111.8,54.44,.344,10.67),(21.06,-153.65,56,.4012,11.81)]):
  reframe((x*sg,y,z),sg*Y,(-sl*sg,0,1))
  tab(0,5.44,-.83,span,10.84,.943,smoke,.74)
  tab(0,5.46,.091,span-.22,10.54,.201,worn if i else blued,.691)
  tab(0,2.31,.267,span-.31,.13,.078,graph,.04)
  tab(0,2.57,.269,span-.31,.058,.064,brass,.014)
  for off in [-1,1]:
   tab(off*(span*.5-.67),5.48,.278,.112,8.57,.099,matt)
   for h in [1.08,3.45,9.58]:joint(off*(span*.5-.66),h,.387)
  if i:
   tab(-.26,7,.29,6.83,4.18,.128,graph,.23)
   tab(-.26,7,.409,6.54,3.92,.165,side,.19)
   for dx in [-1.94,1.94]:
    tab(dx,6.98,.564,.324,1.17,.118,matt)
    tab(dx,6.95,.655,.13,.77,.096,brass)
   for dx in [-3.92,3.55]:line(dx,3,dx,9.11,.37,.089,graph)
  else:
   for off in [-1,1]:
    tab(off*1.79,7.2,.282,3.29,4.31,.076,matt,.287)
    tab(off*1.79,7.2,.35,3.07,4.12,.099,side,.26)
    tab(off*1.79,8.21,.43,1.85,.35,.092,steel)
    for j in [-1,1]:joint(off*1.79+j,5.67,.461)
   tab(0,3.64,.28,6.05,.41,.09,graph)
   tab(-1.82,3.64,.351,1.78,.178,.062,amber)
  for j in range(55):
   stain(U(-span*.31,span*.31),U(.6,1.96),U(.023,.094),U(.038,.41),.297,C([field,side,oxide]))
 # Perimeter scuff rail. Seal the leading conduits into a chased cover.
 for j in range(2):
  xx=sg*(6.24+j*1.26)
  a=V((xx,-94.72,54.3));bb=V((xx*.94,-105.14,64.97))
  for t0 in [.14,.67]:
   rod(a.lerp(bb,t0),a.lerp(bb,t0+.039),.665 if j else .479,steel,14)
  strut((xx*.75,-88.91,50.27),(xx,-92.13,52.99),1.82,1.87,blued,.289)
 reframe((sg*22.82,-130,52.41),sg*Y,Z)
 for k in [-15.6,-3.67,7.16,13.86]:
  tab(k,.08,-.31,1.26,.97,.419,graph,.093)
  tab(k,.1,.086,.94,.667,.097,slate,.08)
  for j in [-1,1]:joint(k+j*.29,.1,.19,.076)
 tab(0,.34,-.016,26,.071,.072,seam)
 for j in range(51):stain(U(-10,10),.46,U(.028,.177),U(.074,.38),.013,C([matt,side,blued]))
end('塔颈   /   斜面舱盖与包边',.009,hab)
# Lidded parts trolley: dark rubber guards, scuffed corner pieces, twin drawers and casters.
reframe((-20.4,-128.6,53.49),-Y,Z)
for i in [-1,1]:
 for j in [-1,1]:
  a=loc(i*.824,.169,j*.493)
  rod(a-n*.085,a+n*.085,.174,coal,20)
  rod(a-n*.092,a+n*.092,.102,steel,16)
  rod(a+n*.072,a+n*.127,.047,alu,10)
  tab(i*.821,.287,j*.487-.051,.212,.313,.163,slate)
tab(0,.415,-.704,2.09,.174,1.408,graph,.067)
tab(0,.704,-.658,2,.611,1.316,ochre,.093)
for h in [.593,.834]:
 tab(0,h,.627,1.666,.227,.081,steel,.036)
 tab(0,h+.058,.682,1.438,.063,.092,brass,.024)
for i in [-1,1]:
 tab(.946*i,.741,.563,.119,.638,.16,matt,.038)
 joint(i*.952,.624,.721,.044)
 tab(.846*i,.996,.673,.134,.264,.086,silver,.038)
tab(0,1.031,-.737,2.1,.118,1.464,steel,.059)
tab(0,1.101,-.677,1.974,.037,1.314,coal,.019)
for j in range(6):
 x=-.79+.158*j
 line(x,1.166,x,1.18,.01,.031,alu)
 rod(loc(x,1.171,-.57),loc(x,1.171,U(-.27,.13)),.048,brass,10)
 rod(loc(x,1.171,-.551),loc(x,1.171,-.374),.062,tape if j==1 else graph,10)
for k,m in enumerate([linen,silt,linen]):
 rim(loc(.483,1.122+.064*k,.16),q*.714,n*.589,v*.061,m,.088)
for i in [-1,1]:
 tube([loc(i*.924,.96,-.699),loc(i*.89,1.18,-.892),loc(i*.89,1.63,-.97)],.041,brass,8)
# The lid leans back and has a recessed seal, retaining clips and a strap.
reframe((-19.77,-128.6,54.52),-Y,(.43,0,1))
tab(0,.711,-.087,2.11,1.386,.163,ochre,.147)
tab(0,.711,.065,2,1.302,.08,smoke,.121)
tab(0,.711,.146,1.873,1.191,.047,steel,.113)
for x in [-.52,-.29,.14,.32,.564]:
 tab(x,.732,.189,.101,U(.651,.897),.082,brass if x<0 else matt)
 tab(x,.517,.268,.162,.38,.097,tape if x<0 else coal)
tab(0,.683,.367,1.642,.122,.058,coal)
for x in [-.827,.827]:joint(x,.69,.407)
for i in range(33):stain(U(-.841,.84),1.377,.052,.071,.09,C([side,alu,graph]))
# A live hose loop, strain relief, loose lead and hanging hook.
def cord(P,r,m):
 pp=list(map(V,P));curve=[]
 for j in range(len(pp)-1):
  a=pp[max(0,j-1)];b0=pp[j];c=pp[j+1];d=pp[min(j+2,len(pp)-1)]
  for i in range(6):
   t=i/6;curve.append(.5*(2*b0+(c-a)*t+(2*a-5*b0+4*c-d)*t*t+(d-a+3*(b0-c))*t*t*t))
 curve.append(pp[-1]);tube(curve,r,m,8)
cord([(-18.03,-133.92,54.79),(-18.66,-134.89,54.21),(-19.02,-134.69,53.69),(-19.61,-133.34,53.571),(-19.43,-132,53.56),(-20.11,-130.61,53.56),(-20.12,-129.65,54.21)],.065,coal)
cord([(-18.04,-133.81,54.72),(-18.2,-133.77,54.13),(-18.69,-132.85,53.59),(-18.38,-131.14,53.579),(-19.22,-130.73,53.55),(-19.84,-129.57,54.02)],.033,tape)
for i in range(3):
 pts=[(-20.52+cos(j*tau/34)*(.55+i*.096),-130.88+sin(j*tau/34)*(.51+i*.11),53.546+.053*i+.036*sin(j*2*tau/34)) for j in range(35)]
 tube(pts,.053,coal,8)
for x0 in [-19.17,-20.63]:
 rod((x0,-131.77,53.558),(x0-.16,-132.17,53.576),.068,alu,10)
end('检修点   /   台车、套筒与软管',.008,hab)
# Wrapped service blanket with varying crease lengths and sag across the fold.
rows=[]
for j in range(93):
 t=j/92;yy=-139.91+2.83*t
 drop=.41+.31*sin(2.25*t+.41)+.19*cos(4.78*t+.38)+.084*sin(13.33*t)+.18*t
 base=[]
 for i in range(35):
  f=i/34;u=(f-.43)
  x=-22.61-.126*tanh(u*18)-.162*u
  z=54.719-(drop*1.77 if u>=0 else 1.4)*sqrt(u*u+.002)
  a=(.071*sin(t*19+u*2.9)+.088*sin(t*34-u*3.1)+.041*cos(t*49+u*3.6)+.012*cos(t*67-u*23))
  x-=u*a*2.14
  z+=.049*a+.036*sin(12*t+f*2)+.059*u*sin(13*f+18*t)
  base.append(V((x,yy+.111*u*sin(t*14+u*4),z)))
 row=base+[pt+V((.02*tanh((i/34-.43)*18),0,-.012)) for i,pt in reversed(list(enumerate(base)))]
 rows.append(row)
loft(rows,canvas)
cloth=end('外廊   /   搭在栏杆上的隔热布',0,hab)
for f in cloth.data.polygons:f.use_smooth=len(f.vertices)==4
