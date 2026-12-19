# Aft cheeks curl around the end bosses before terminating in a long planar lip.
def return_shape(P,j):
 x,y,z=P.T.copy()
 t=y-(357 if j>0 else 302)
 a=blend((-t-94)/100);b0=blend((-t-194)/135)
 m0=blend((abs(x)-193)/112)
 norm=(z-(31 if j>0 else -42))*j
 rail=np.minimum(70,54-t*.078)
 P[:,2]+=j*a*((rail-norm)*(.33+.24*b0)+7.4*b0-2.8)
 P[:,1]-=a*(9+17*m0*b0)
 return P
for ob in meshes():
 if '翼面' in ob.name or '掠翼' in ob.name or '翼根 · 扇形' in ob.name:
  j=1 if '上掠翼' in ob.name or ob.name.endswith(' 1') else -1
  update(ob,return_shape(data(ob),j))
for sn in both():
 for j,y,z in [(1,357,31),(-1,302,-42)]:
  def uv(u,v):return (y+u,z+j*v)
  def cheek(x,X,p,k,r=0):poly(x,X,[uv(*pt) for pt in p],k,r)
  def rib(x,X,p,q,w,k):splice(x,X,uv(*p),uv(*q),w,k)
  cheek(289,348,[(-174,69),(-150,80),(-19,44),(9,35),(27,16),(17,-14),(-34,-12),(-76,14)],ash,.054)
  cheek(305,351,[(-164,68),(-138,70),(-21,39),(7,29),(10,5),(-22,-14),(-62,6)],iron,.034)
  cheek(335,353,[(-176,68),(-143,78),(-34,46),(-19,37),(-45,33),(-121,56)],slate,.03)
  cheek(326,354,[(-169,69),(-133,72),(-49,45),(-36,41),(-48,40),(-145,64)],fog)
  cheek(322,353,[(-173,60),(-146,61),(-119,45),(-63,3),(-38,-10),(-6,-16),(13,-13),(31,4),(31,-12),(17,-24),(-25,-25),(-54,-18),(-78,-3),(-138,45)],clay)
  rib(337,355,(-165,62),(-134,55),4,pearl)
  rib(348,354,(-124,54),(-39,0),5.8,slate)
  rib(352,355,(-98,35),(-47,1),2.44,al)
  for i in range(4):
   a=-83+i*13
   rib(347,352,(a,30-i*2),(a+10,27-i*2),2.05,ash)
   rib(347,353,(a+1,31-i*2),(a+1,24-i*2),1.85,slate)
  disk(345,356,y,z,22,rub,21)
  disk(355,359,y,z,17,ash,16)
  disk(358,361,y,z,12,slate,11)
  for k0 in range(12):
   a=k0*tau/12
   arc(353,358,y,z,17,20.7,a+.021,a+.493,clay if k0 in [1,2,6,7,8] else slate,6)
   disk(357,359,y+18.6*cos(a+.27),z+18.6*sin(a+.27),.81,al,n=6)
  for t in [-8,0,8]:
   pad(358,y+t,z,6.6,17,iron,4)
   pad(361,y+t,z,4.9,12.9,slate,2.61)
   pad(363,y+t,z+3*j,3.7,1,al,1.12)
  ob=finish('回掠翼 · 三角内衬 '+str(j),.137)
  update(ob,return_shape(data(ob),j))
