picks=[10,20,21]
def seat_refine(i):
 p=GFore(i)
 for vv,lo,hi in gparts(p):
  if 0 not in vv[0][p.layer]:continue
  fs={f for v in vv for f in v.link_faces}
  is_root=hi[2]>21. and hi[1]<55
  is_shoulder=lo[1]<-16 and hi[1]>40
  if is_root:
   # Flare the foot into the deck. Keep the upper ring bearing at the measured height.
   d=1 if lo[0]>0 else -1
   for v in vv:
    x,y,z=v.co
    h=max(0,min(1,(22.4-z)/9.6))
    a=max(0,min(1,(y-39.3)/11.))
    v.co.x=d*(10.4+(abs(x)-11.35)*.79)
    v.co.y=y-2.15*a*h
    v.co.z=z-h*(1.37+3.56*a)
   for f in fs:
    if f.material_index==24:f.material_index=48
    if f.material_index==25:f.material_index=9
  elif is_shoulder:
   for f in fs:
    if f.material_index==24:f.material_index=48
    if f.material_index==25:f.material_index=9
   for v in vv:
    x,y,z=v.co;u=max(0,min(1,(y-40.)/13.))
    v.co.x=x*(1-.113*u)
    v.co.z=z*(1-.24*u)
  else:
   for v in vv:
    x,y,z=v.co
    t=max(0,min(1,(y-44.)/25.5))
    v.co.y+=t*(3.29 if i==19 else 3.33)
    v.co.z*=1-.041*t
   for f in fs:
    q=f.calc_center_median()
    if q.y>37 and f.material_index==24:f.material_index=47
    if f.material_index==32 and q.y>53:f.material_index=16
 p.finish()
for gi in (19,20):seat_refine(gi)
UnifiedBridge(9).build()
s['修订说明']='三体舰队 · 舰身同材质精修。低矮横向舰桥，收窄预警舰环座并将支座嵌入前甲板。'
# end GE
