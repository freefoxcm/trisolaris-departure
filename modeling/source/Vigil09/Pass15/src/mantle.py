# Continuous shoulder skins. Each has a top facet rolling into the outer sheer,
# a recessed inhabited strip, and a load-bearing return under the nacelle.
# y, inside, outer, top, bottom, crown radius allowance, shoulder drop
K=[(-289,32,69,21.7,-20,7.8,5.8),(-275,30,77.6,27.4,-24.5,8,8.1),(-255,28.1,89.4,35.18,-29,10.4,11.88),(-224,27,98,40.16,-33.9,12.71,14.72),(-194,26,106,42.62,-35.16,14.73,15.7),(-157,25.5,112.4,43.4,-35.66,15.95,16.83),(-129,24,116.16,41.72,-34.71,16.08,16.66),(-113,24,116.31,39.83,-33.63,15.38,15.28),(-101,23.8,111.62,36.83,-32.52,14.6,13.83),(-81,23,95,32.21,-29.8,12.78,11.7),(-52,21.1,72.65,27.55,-24.6,10.62,9.14),(-30,18,55.98,22.36,-19.71,8.04,6.38),(-19,16,44.7,19.42,-16.71,6.35,5.6)]
K=[r for r in K if r[0] not in (-275,-224,-129,-81,-52)]
def dims(y):
 for a,z in zip(K,K[1:]):
  if y<=z[0]:break
 u=max(0,min(1,(y-a[0])/(z[0]-a[0])))
 return [l+(r-l)*u for l,r in zip(a[1:],z[1:])]
def profile(y):
 inn,out,high,low,ch,drop=dims(y);a=inn+min(7.6,ch*.7);b1=out-ch
 z=high-drop;w=b1-a
 # keel, inner shelf, crown, rolled edge, deep reveal, belly
 return [(inn,low+7),(inn,high-8),(a-2.5,high-.66),(a,high),(a+w*.44,high+.36),(b1,high-.7),
  (b1+ch*.073,high-.754),(b1+ch*.139,high-1.81),(out-1.84,z+1.79),(out-1.55,z+1.18),(out-.46,z-.49),
  (out-.15,10.26),(out-1.4,8.75),(out-7.6,8.03),(out-10.21,6.58),(out-10.21,-6.45),(out-7.5,-7.66),
  (out-2.61,-8.47),(out-1.4,-9.6),(out-2.71,min(-11.27,low+9.1)),(out-4,min(-12.68,low+7.33)),(out-ch,low+.65),(out-ch-3.16,low),(inn+6.56,low+.81)]
def at(y,u,h,k=3,l=5):
 p=profile(y);a=V(p[k]);c=V(p[l])
 if k==3:
  t=.44;d=V(p[4]);q=a.lerp(d,u/t) if u<t else d.lerp(c,(u-t)/(1-t))
 else:q=a.lerp(c,u)
 n=V((a.y-c.y,c.x-a.x)).normalized()
 return V((sg*(q.x+n.x*h),y,q.y+n.y*h))
def top(y,u,h):return at(y,u,h,3,5)
def slope(y,u,h):return at(y,u,h,7,8)
def rimwall(y,u,h):return at(y,u,h,10,11)
def skirt(y,u,h):return at(y,u,h,20,21)
def belt(y,u,h):return at(y,u,h,14,15)
def fender(y,u,h):return at(y,u,h,18,19)
for sg,lr in [(-1,'左'),(1,'右')]:
 def sect(y):return [V((sg*x,y,z)) for x,z in profile(y)]
 heights=sorted(set([r[0] for r in K]+[j for j in range(-288,-19,3)]))
 rows=[sect(i) for i in heights]
 smoothloft(lr+'   /   艉肩整体外壳',rows,[matt,side,field,alloy,alloy,alloy,side,field,side,side,side,matt,ink,graph,dark,graph,ink,matt,side,side,field,side,side,matt],.108,.048)
 # Recessed service ribbon. No global grid of tiles.
 bands(top,-279,-39,.007,.108,matt,.125,-.09,step=1.44,front=.045,tail=.057)
 bands(top,-274,-47,.105,.116,brass,.153,-.16,step=1.57,front=.036,tail=.053)
 # The shoulder line follows the bow inlay, with a subtle break fore of the service well.
 load("chine")
 bands(top,-243,-139,.931,.947,brass,.137,-.126,step=1.24,front=-.019,tail=.004)
 bands(top,-105,-55,.904,.929,amber,.136,-.16,step=1.28,front=.02,tail=-.122)
 bands(slope,-267,-56,.67,.736,brass,.11,-.144,step=1.3,front=.047,tail=-.03)
 bands(slope,-257,-65,.746,.77,graph,.104,-.13,step=1.21,front=.047,tail=-.03)
 bands(slope,-224,-187,.195,.266,matt,.158,-.13,front=.13)
 bands(rimwall,-267,-49,.733,.82,ink,.142,-.083,step=1.06)
 bands(fender,-269,-44,.142,.275,matt,.173,-.113)
 bands(skirt,-256,-58,.27,.312,brass,.171,-.12)
 # Expansion joints are localized at mounting stations. Swept laps rather than rectangular courses.
 for j,(y,span,ua,ub) in enumerate([(-247,5,.19,.83),(-197,6,.133,.654),(-141,-7.71,.127,.76),(-101,-4.13,.56,.93),(-72,-4.28,.13,.793)]):
  bands(top,y-.065,y+.065,ua,ub,seam,.097,-.14,skew=span)
  bands(top,y+.12,y+.254,ua+.02,ub-.03,silver,.076,-.15,skew=span)
 for y,le in [(-230,1.2),(-168,1.21),(-100,-1.29),(-69,-1.75)]:
  bands(slope,y,y+.22,.016,.971,matt,.104,-.116,skew=le)
 for y,t,u,m in [(-244,-200,.68,field),(-138,-109,.24,field),(-185,-159,.742,alloy),(-99,-70,.45,field)]:
  bands(top,y,t,u,u+.18,m,.103,-.14,step=1.23,skew=3,tail=-.066)
 for y,t in ([(-229,-220),(-149,-127)] if sg<0 else [(-181,-166),(-96,-84)]):
  bands(slope,y,t,.16,.414,matt,.179,-.139,step=.84,skew=-2.36)
  for j in range(int((t-y-2.41)/1.635)):
   yy=y+1.3+j*1.635
   bands(slope,yy,yy+.63,.191,.381,side,.371,.148,step=.73,skew=-1.81)
 end(lr+'   /   纵向识别线与热缝',.026,aft)
 # Dorsal radiator beds with one long inset and one shorter companion on each side.
 for y,u,w,l,sty in ([(-174,.363,12.61,34.6,1),(-179,.595,7.91,23.82,1),(-227,.422,7.68,12.42,0),(-124,.528,7.2,7.2,2),(-107,.357,5.84,10.4,0),(-70,.48,5.4,10.9,0)] if sg>0 else [(-172,.361,12.79,34.42,1),(-169,.585,7.66,22.47,1),(-221,.412,7.63,12.31,0),(-125,.456,7.04,7.04,2),(-115,.683,5.41,9.64,0),(-85,.362,5.81,9.91,0)]):
  if sty!=1:plate(deck,y,u,w,l,sty)
  elif u<.5 and sg<0:plate(deck,y-2,.37,10.58,24.3,1)
  elif u>.5 and sg>0:plate(deck,y+2,.586,8.5,19.2,1)
 for y0,t,u in [(-211,-174,.767),(-163,-141,.187),(-128,-79,.833),(-249,-209,.191)]:
  path(deck,u,y0,t,.104,seam,.051)
 for i,(y,u) in enumerate([(-252,.39),(-237,.18),(-211,.77),(-204,.24),(-154,.562),(-143,.846),(-114,.815),(-98,.225),(-66,.703)]):
  p,q,v,n=frame(deck,y,u)
  rim(p-n*.09,q*2.74,v*1.51,n*.243,matt,.26)
  rim(p+n*.124,q*1.76,v*.55,n*.146,side,.086)
  for sign in [-1,1]:
   a=p+q*1.041*sign;rod(a+n*.09,a+n*.3,.139,alu,8)
 # Small areas of abrasion radiate from actual fasteners, leaving the large surfaces quiet.
 for y,u in [(-198,.223),(-205,.663),(-143,.332),(-124,.56),(-98,.793),(-239,.384)]:
  for k in range(22):
   v0=u+U(-.035,.035);y0=y+U(-1.33,1.33)
   bands(deck,y0,y0+U(.23,2.3),v0,v0+U(.0012,.003),C([side,field,silver]),.041,-.04,step=.71,tail=.002)
 end(lr+'   /   低位散热井与检修构件',.036,aft,2)
 # A continuous inner gallery carries slim ducts, windows and offset fairings.
 for u,r,m in [(.153,.585,slate),(.78,.74,brass),(.934,.254,alu)]:
  path(belt,u,-278,-33,r,m,.31,2.2)
 for i,(y,t) in enumerate([(-276,-252),(-248,-206),(-202,-179),(-175,-148),(-145,-103),(-100,-81),(-78,-58),(-56,-32)]):
  bands(belt,y,t,.19,.75,graph,1.48,-.25,step=1.18,skew=1.58)
  if i not in (0,3,6):
   bands(belt,y+1,t-1.7,.31,.53,dark,1.68,1.28,step=1.35,skew=.34)
   for k in range(int((t-y-4)/2.93)):
    yy=y+2.63+2.93*k
    if U(0,1)<.32:continue
    bands(belt,yy,yy+U(1.22,2.21),.345,.43,C([W[0],W[1],W[2],W[3],W[3]]),1.762,1.567)
  else:
   for yy in range(y+2,t-2,2):bands(belt,yy,yy+.76,.244,.694,side,2.6,1.1,skew=.62)
  # Reinforced elbow underneath the overhang
  for yy in ([y+.5] if i%3 else [y+.5,t-1.74]):
   a=belt(yy,.5,1.22)
   strut(a+sg*X*5.48-Y*2.35-Z*10.1,a+sg*X*5+Y*2.45+Z*10,1.97,2.85,matt,.44)
   strut(a+sg*X*6.63-Y*1.96-Z*8,a+sg*X*6.23+Y*2.08+Z*8,1.16,.86,side,.18)
 end(lr+'   /   内凹通廊与导流边',.055,aft)
