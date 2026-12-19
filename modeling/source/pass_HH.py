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
   # Keep the feet on their welded seats. Only the short tapered knee spans the change in angle.
   if a[2]>-25.2 and c[2]<25.2:continue
   beam=(len(vv)==64 and c[2]-a[2]>50)
   rot=Matrix.Rotation(rake,3,'X')
   for v in vv:
    if beam:
     d=1 if v.co.x>0 else -1;k=1 if c[2]>40 else -1
     start=Vector((d*(21.6 if k>0 else 17.1),mid,k*(9.62 if k>0 else 14.1)))
     phi=radians(45 if k>0 else 56)
     end=Vector((d*76.9*cos(phi),mid,k*76.9*sin(phi)))
     if (v.co-start).dot((end-start).normalized())<12:continue
    v.co=pivot+rot@(v.co-pivot)
  self.o['环阵后倾角度']=TILT_DEGREES
  self.finish()
for hi in (19,20):RakedRing(hi).pitch(hi)
s['修订说明']='三体舰队 · 预警舰环阵向舰尾后倾 14°，原航向与双喷口不变。'
# end HH
