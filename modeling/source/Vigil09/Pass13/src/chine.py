# Formed covers on a single continuous substrate. Laps taper out at both ends.
def interp(rows,y):
 for a,d in zip(rows,rows[1:]):
  if y<=d[0]:break
 t=max(0,min(1,(y-a[0])/(d[0]-a[0])))
 return [l+(r-l)*t for l,r in zip(a[1:],d[1:])]
lids=[
 ([(-286,.24,.59,.38),(-268,.165,.582,1.48),(-254,.166,.607,1.72),(-243,.169,.712,1.47),(-213,.176,.729,1.32),(-201,.246,.671,1.13),(-198,.275,.508,.71)],field),
 ([(-197,.269,.514,.68),(-194,.194,.694,1.19),(-179,.188,.736,1.54),(-158,.185,.719,1.45),(-149,.195,.639,1.26),(-144,.282,.554,.65)],alloy),
 ([(-143,.282,.555,.75),(-138,.184,.715,1.37),(-119,.188,.802,1.72),(-113,.19,.807,1.65),(-101,.212,.746,1.49),(-86,.234,.702,1.37),(-69,.319,.635,.83),(-57,.471,.58,.38)],field),
 ([(-234,.818,.899,.37),(-208,.796,.914,.86),(-158,.786,.949,1.1),(-142,.831,.942,.56)],side)]
def deck(y,u,h):
 for tab,_ in lids:
  if tab[0][0]<=y<=tab[-1][0]:
   l,r,z=interp(tab,y)
   if l<u<r:return top(y,u,h+z)
 return top(y,u,h)
for tab,m in lids:
 rows=[]
 for y in sorted(set([t[0] for t in tab]+[v[0] for v in K if tab[0][0]<v[0]<tab[-1][0]]+list(range(tab[0][0]+1,tab[-1][0],3)))):
  l,r,z=interp(tab,y);dx=min(.031,(r-l)*.19);mid=min(r-dx*1.2,max(l+dx*1.2,.44))
  rows.append([top(y,u,h) for u,h in [(l-.007,-.35),(l-.007,.32),(l,.42),(l,z*.71),(l+dx,z),(mid,z),(r-dx,z),(r,z*.71),(r,.42),(r+.007,.32),(r+.007,-.35)]])
 loft(rows,[dark,graph,seam,side,m,m,side,seam,graph,dark,dark])
end(lr+'   /   斜接整流罩与错层折边',.043,aft)
# Recessed cooling duct around the spindle. Limit hardware to the places with an attachment.
for y,t in [(-268,-211),(-187,-117),(-92,-49)]:
 bands(top,y,t,.052,.149,dark,.25,-.18,step=1.16)
 for u,r,m in [(.067,.4,slate),(.102,.52,brass),(.134,.278,alu)]:
  path(top,u,y+.41,t-.36,r,m,.65,2.8)
 for yy in range(y+2,t-1,9):
  p,q,v,n=frame(top,yy,.101)
  w=(top(yy,.147,0)-top(yy,.052,0)).length
  rim(p+n*.84,q*(w+1.17),v*1.46,n*.56,matt,.23)
  rim(p+n*1.38,q*(w+.91),v*.73,n*.21,side,.14)
  for i in (-1,1):
   j=p+q*(w*.5+.17)*i
   rim(j-n*.2,q*.76,v*1.74,n*1.74,graph,.16)
   rod(j+n*1.54,j+n*1.8,.204,silver,10)
# Longitudinal vent lips and inspection plates radiating from the fin saddle.
for y,t,u,w in [(-264,-239,.286,.089),(-233,-207,.593,.072),(-211,-162,.843,.049),(-132,-112,.245,.061)]:
 bands(deck,y,t,u,u+w,dark,.26,-.26,step=1.05,skew=1)
 for k in range(int((t-y-1)/1.86)):
  a=y+1+1.86*k
  bands(deck,a,a+.872,u+.004,u+w-.004,side,.625,.156,step=.75,skew=.73)
 for v0 in [u-.006,u+w+.006]:path(deck,v0,y,t,.142,slate,.37,1.9)
for y,u,w,l in [(-270,.444,4.6,7.1),(-252,.499,5.21,8.4),(-211,.334,6.61,5.18),(-139,.36,5.6,4.1),(-112,.618,5.45,7.47),(-90,.488,6,8.83)]:
 plate(deck,y+(0 if sg>0 else 1.65),u,w,l,0)
for y0,ua,ub,sk in [(-263,.187,.551,1),(-244,.186,.639,-3.6),(-219,.21,.657,-1.84),(-155,.225,.668,2.11),(-131,.298,.73,2.15),(-101,.236,.694,-1.78),(-80,.316,.611,-2.28)]:
 def rule(t):return deck(y0+(t-.5)*sk,ua+t*(ub-ua),.02)
 tube([rule(i/12) for i in range(13)],.12,seam,8)
 for t in [.078,.128,.856,.916]:
  p=rule(t)+Y*.53
  rod(p-Z*.24,p+Z*.17,.164,brass,10)
for y0,w0 in [(-120,3.68),(-113.6,1.22)]:
 bands(top,y0,y0+w0,.827,1.002,amber,.162,-.18,step=.81,skew=-1.26)
 bands(slope,y0-.96,y0+w0-.96,.015,.58,amber,.175,-.14,step=.92,skew=-.42)
 bands(deck,y0+.87,y0+w0+.87,.58,.767,amber,.11,-.21,step=.84,skew=-.78)
# Leading-edge cheek and lower chine darken in the recess behind the upper overhang.
for y,t,u in [(-254,-196,.236),(-193,-131,.168),(-107,-54,.216)]:
 bands(rimwall,y,t,u,.631,matt,.29,-.17,step=1.64,skew=-3.6)
 bands(rimwall,y+1.07,t-1.42,u+.063,.578,side,.52,.151,step=1.46,skew=-3.32)
 path(rimwall,.699,y,t,.23,brass,.33,1.5)
for y,t in [(-236,-221),(-183,-161),(-91,-77)]:
 bands(rimwall,y,t,.275,.53,dark,.694,.42,skew=-.38)
 for j in range(y+1,t-1,2):
  bands(rimwall,j,j+.741,.292,.51,slate,.88,.58,skew=-.33)
for y,t in [(-237,-205),(-179,-148),(-99,-65)]:
 bands(fender,y,t,.384,.881,side,.53,-.213,step=1.39,skew=2.14)
 bands(fender,y+2,t-4,.443,.541,graph,.642,.338,step=1.21,skew=.73)
end(lr+'   /   散热唇口与维修廊线束',.026,aft)
