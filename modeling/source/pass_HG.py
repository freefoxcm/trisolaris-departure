picks=[20,21,120]
# Rake relative to a vertical plane normal to the heading. Positive moves the crown aft.
TILT_DEGREES=14.0
class RakedRing(Fold):
 def pitch(self,i):
  mid=-7 if i==19 else -9
  pivot=Vector((0,mid,0));rake=radians(TILT_DEGREES)
  for vv,a,c in gparts(self):
   # The full annulus, edge returns and clamps rotate rigidly about the same pivot.
   outside=min(math.hypot(v.co.x,v.co.z) for v in vv)>65
   if outside:
    rot=Matrix.Rotation(rake,3,'X')
    for v in vv:v.co=pivot+rot@(v.co-pivot)
    continue
   if a[2]>-22.1 and c[2]<25.05:continue
   # Vary the angle smoothly along each yoke, locking its seat and outer ferrule.
   for v in vv:
    t=max(0,min(1,(abs(v.co.z)-22.12)/24))
    if t:
     rot=Matrix.Rotation(rake*t*t*(3-2*t),3,'X')
     v.co=pivot+rot@(v.co-pivot)
  self.o['环阵后倾角度']=TILT_DEGREES
  self.finish()
for hi in (19,20):RakedRing(hi).pitch(hi)
s['修订说明']='三体舰队 · 预警舰环阵向舰尾后倾 14°，原航向与双喷口不变。'
# end HG
