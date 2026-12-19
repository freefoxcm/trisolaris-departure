jshots=[[5,[197,308,251],[0,8,0],""],[4,[229,-299,224],[0,4,0],"Aft"],[12,[242,-284,-222],[0,-6,0],"Low"]]
# JE to JF. Lift the outer ends, keeping the central shield and the shortened body fixed.
def shallow_arch(i,span,rise):
 p=Fold(i)
 zone=next(g.index for g in p.o.vertex_groups if '后掠拱盾' in g.name)
 inv=p.ax.inverted()
 count=0
 for v in p.bm.verts:
  if zone not in v[p.layer]:continue
  pt=inv@v.co
  x=abs(pt.x)
  if x<=span*.32:continue
  # Convert local width back to the curved surface parameter, including the swept tip.
  f=x/span
  if f>.865:
   off=x-.865*span
   f=.865+2.*off/(span+math.sqrt(span*span+34.*off/(.135*.135)))
  k=min(1.,(f-.32)/.68)
  dz=.26*(rise+29.)*k*k
  v.co+=p.ax@Vector((0.,0.,dz))
  count+=1
 assert count>10000
 print('JF',i+1,count,round((rise+29)*.26,3),flush=True)
 p.finish()
for idx,w,r in zip((1,2,3,4,10,11,12,13),(81,77,71,94,88,75,74,79),(29.1,30.4,27.5,32.7,29.8,27.7,30.3,28.6)):
 shallow_arch(idx,w,r)
s['修订说明']='三体舰队 · 保留收短的前段与中脊，减小 8 艘护卫舰前盾两侧的下垂幅度。'
# end JF
