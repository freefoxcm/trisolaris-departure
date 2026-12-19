# Each twin assembly follows the crosswise slope of the outer armour.
# Use the actual section at the seat, removing formation bank and yaw.
def shoulder_angle(deck,ax):
 def section_point(f):
  # Invert the swept deck's longitudinal coordinate at the pivot.
  k=deck.taper*(f-.47)/(.53*54)
  t=(-42.15-12*k)/(1+k)
  return Vector(deck.pt(f,t))
 a,c=section_point(.64),section_point(.902)
 assert abs(a.y-c.y)<.0001
 sx,sy,sz=[v.length for v in ax.col]
 return math.atan2((a.z-c.z)*sz,(c.x-a.x)*sx)

class InclinedShoulder(Shoulder):
 def __init__(self,i):
  super().__init__(i)
  self.mount=False
  self.roll=shoulder_angle(self,self.ax.to_3x3())
  self.lift=[1.57,.83,1.68][self.v]-(.26 if self.i==14 else 0)
  print('ROLL',i+1,math.degrees(self.roll),flush=True)
 def vertex(self,p):
  v=super().vertex(p)
  if self.zone not in (6,7) and not self.mount:return v
  d=-1 if self.zone in (6,8) else 1
  A=self.ax.to_3x3()
  center=A@Vector((d*self.anchor,-42.15,13.18))
  R=Matrix.Rotation(d*self.roll,3,A.col[1].normalized())
  v.co=center+R@(v.co-center)+A.col[2]*self.lift
  return v
 def shoulder(self,d):
  self.mount=False
  super().shoulder(d)
  self.mount=False
for idx in (5,6,7,14,15,16):InclinedShoulder(idx).build()
s['修订说明']='三体舰队 · 两侧副炮随外侧甲板横向下倾，撤销水平内收。'
