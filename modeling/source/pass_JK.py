jshots=[[5,[197,308,251],[0,8,0],""],[4,[229,-299,224],[0,4,0],"Aft"],[12,[380,-38,64],[0,-21,3],"Side"]]
# JK. A shallower crown with a lower leading edge. Work in each escort's local axes.
def lower_crown(idx):
 p=Fold(idx);inv=p.ax.inverted()
 cap=p.o.vertex_groups[-1].index
 assert '后掠拱盾' in p.o.vertex_groups[-1].name
 def smooth(a,b,v):
  t=min(1.,max(0.,(v-a)/(b-a)))
  return t*t*(3.-2.*t)
 count=0
 for v in p.bm.verts:
  layer=v[p.layer]
  if not (cap in layer or 0 in layer):continue
  q=inv@v.co
  # Feather the correction out at the fixed aft mounting edge.
  lateral=smooth(19.,47.,abs(q.x))
  forward=smooth(-20.,11.,q.y)
  blend=1.-(1.-lateral)*(1.-forward)
  # Only the metal immediately under the shield needs to follow the lowered shell.
  if cap not in layer:
   blend*=smooth(-5.,11.,q.z)
  if blend<=0.:continue
  drop=1.85+.14*(q.z+15.)
  v.co+=p.ax@Vector((0,0,-drop*blend))
  count+=1
 assert count>18000
 print('JK',idx+1,count,flush=True)
 p.finish()
for jk_idx in (1,2,3,4,10,11,12,13):lower_crown(jk_idx)
s['修订说明']='三体舰队 · 护卫舰前盾降低，拱顶压平，后缘逐渐接回原甲板。'
# end JK
