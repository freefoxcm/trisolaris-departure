jshots=[[5,[197,308,251],[0,8,0],""],[4,[229,-299,224],[0,4,0],"Aft"],[12,[242,-284,-222],[0,-6,0],"Low"]]
# JJ. Slide the entire shield and its trim as one unit in local coordinates.
def lap_shield(i,distance):
 p=Fold(i);inv=p.ax.inverted()
 zone=p.o.vertex_groups[-1].index
 assert '后掠拱盾' in p.o.vertex_groups[-1].name
 for vv,lo,hi in gparts(p):
  groups=vv[0][p.layer].keys()
  cap=zone in groups
  fairing=0 in groups
  top=fairing and (len(vv)>1000 or len(vv)==32)
  if not cap and not fairing and hi[1]<6.4:continue
  for v in vv:
   q=inv@v.co;y=q.y
   if cap:
    q.y-=distance
   elif top:
    # Preserve the final tangent at the lap. Bury the old aft end under the main deck.
    k=min(1.,max(0.,(5.5-y)/33.7))
    q.y-=distance*(1.-.54*k*k*(2.-k))
    q.z-=3.95*k*k
   elif fairing:
    # Carry the cheek back as well, matching the lower lip at the bow.
    q.y-=distance*min(1.,max(0.,(y+16.)/101.))
   elif y>6.4:
    q.y=6.4+(y-6.4)*(1.-distance/63.)
   else:continue
   v.co=p.ax@q
 print("JJ setback",i+1,distance,flush=True)
 p.finish()
for jj_index,jj_distance in zip((1,2,3,4,10,11,12,13),(25.,24.,26.,26.,24.,26.,25.,26.)):
 lap_shield(jj_index,jj_distance)
s['修订说明']='三体舰队 · 护卫舰前盾向后覆盖前甲板，缩短外露衔接段，沿用原有盾形和涂装。'
# end JJ
