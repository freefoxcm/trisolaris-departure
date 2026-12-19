# The whole weapons cluster now sits over the aft third, clear of the foredeck.
class SternHalo(Halo):
 def vertex(self,p):
  x,y,z=p
  if self.zone==2:
   # Aft command pedestal, broad rear edge sitting across the old ID hatch.
   return super().vertex((1.09*x,-36.8+.87*y,22.6+1.13*(z-21.25)))
  if self.zone in (3,4):
   # Short, level paired emitters. End the casing before it reaches the old bridge.
   return super().vertex((1.09*x,-36.8+.536*y,22.55+1.1*(z-22.62+.194*y)+.012*y))
  if self.zone in (6,7):
   center=[20.2,21.23,18.48][(self.i-5)%9]
   seat=[21.3,21.4,24.3][(self.i-5)%9]-(.65 if self.i>10 else 0)
   return super().vertex((math.copysign(seat+.927*(abs(x)-center),x),-42.15+.92*(y+15.7),z-.29))
  return super().vertex(p)
 def crown(self):
  super().crown()
  self.group('后甲板与舰号')
  P=self.panel
  self.shield(0,-37,[(9.61,12.63,22.6,20.7,8.89,3.01,0),(13.98,13.05,19.61,19.8,9.49,3.75,TITAN),(14.27,12.92,19.31,19.46,9.25,3.64,TRIM),(15.42,11.83,16.82,17.67,8.81,3.25,TITAN),(15.77,11.34,16.18,17.12,8.53,3.11,SEAM)],TITAN)
  for d in (-1,1):
   P(d*10.68,-41.52,15.49,.53,6.51,.49,SEAM,.39,.091,TRIM)
   for j in range(6):P(d*10.68,-46.39+1.63*j,15.92,.32,.51,.196,TRIM if j!=1 else BRASS,.14,.056)
  # The serial is repeated on a raked transom, behind the new pedestal.
  def ramp(x,y,z):return (x,y,13.61+.165*(y+60)+z)
  P(0,-59.1,-3.48,10.78,8.44,3.52,TITAN,2.12,.238,TRIM,axis=ramp)
  P(0,-59.53,-.07,9.78,7.32,.34,SEAM,1.81,.088,axis=ramp)
  P(0,-59.63,.21,9.52,6.96,.33,TITAN,1.76,.075,TRIM,axis=ramp)
  P(0,-60.36,.48,7.43,4.64,.31,IVORY,1.21,.094,axis=ramp)
  serial(self,self.i+1,0,-60.36,8.47,lambda x,y,z:ramp(x,y,z+.782),SEAM)
  P(0,-54.85,.492,7.43,.59,.294,RUST,.23,.058,axis=ramp)
  for d in (-1,1):
   P(d*8.41,-60.36,.49,.4,4.52,.27,SEAM,.27,.068,axis=ramp)
   for j in (-1,1):P(d*8.41,-60.36+j*3.16,.7,.23,.66,.19,TRIM,.14,.054,axis=ramp)
  for d in (-1,1):self.wing(d)
 def build(self):
  self.crown()
  faces=list(self.bm.faces)[self.old:]
  bmesh.ops.recalc_face_normals(self.bm,faces=faces)
  assert all(f.calc_area()>1e-7 and all(e.is_manifold for e in f.edges) for f in faces)
  print(self.o.name,len(faces),'new faces',flush=True)
  self.finish()

for idx in (5,6,7,14,15,16):SternHalo(idx).build()
s['修订说明']='三体舰队 · 攻击舰后甲板武器外观。主副炮位于舰尾宽甲板，舰艏保留原貌。'
