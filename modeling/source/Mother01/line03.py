for sn in both():
 for j in [1,-1]:
  # segmented cladding and a sloping metal cuff following the aerodynamic section
  def lam(l,u,v,V0,h,H,k,n=5):
   foil(j,l,u,v,V0,*sorted([j*h,j*H]),k,.009,n)
  def spline(l,u,v,h,r,k):
   pipe([wing(j,t,v,h*j) for t in np.linspace(l,u,13)],r,k,9)
  for normal in [1,-1]:
   cuts=[2,42,94,129,178,211,255,301,330,362,393,416]
   for n,(p,q) in enumerate(zip(cuts,cuts[1:])):
    for b0,b1 in [(.041,.25),(.259,.59),(.603,.866)]:
     k=C([clay,slate,fog,clay,fog]) if normal==1 else C([ash,slate,slate,fog])
     lam(p,q-.87,b0,b1,.67*normal,1.032*normal,k,8)
     if n in (1,3,6,8) and b0==.259:
      lam(p+3,q-4,.28,.57,normal,1.079*normal,iron)
      for r in np.linspace(p+5,q-6,8):lam(r,r+1.2,.3,.54,normal,1.15*normal,slate,2)
     elif b0==.603:
      lam(p+4,p+7,.66,.81,.95*normal,1.091*normal,ash)
      lam(q-8,q-6,.66,.76,.92*normal,1.085*normal,pearl)
     elif n==2 and b0==.041:lam(p+1,q-1,b0,.24,.91*normal,1.068*normal,red)
   spline(5,370,.886,normal*.92,.9,ash)
   spline(9,285,.914,normal*.86,.56,al)
  for a in [14,36,89,122,159,194,234,266,307,336,368]:
   foil(j,a,a+.78,.954,1.037,-.61,.61,ash,.01,2)
   foil(j,a+4,a+11,1,1.037,-.35,-.22,slate,.01,2)
  # deep tapered root frame
  for n in [0,1]:
   spline(170+18*n,392,.697+.092*n,-1.15,2.21 if not n else 1.63,ash if not n else al)
  for t in (177,201,221,266,288,304,327,365):
   lam(t,t+4,.609,.83,-1.35,-.81,slate)
  y=357 if j>0 else 302;z=31 if j>0 else -42
  # ventilated recessed rib along the inboard edge
  for v in [.21,.56]:
   pts=[wing(j,t,v,-j*.64) for t in [119,160,208,263,303,350]]
   for i,(p,q) in enumerate(zip(pts,pts[1:])):
    strut((p[0],p[1],p[2]-j*7),(q[0],q[1],q[2]-j*9),9,18,ash,2.1)
  disk(317,349,y,z,24,iron,21)
  disk(346,351,y,z,19,slate,17)
  disk(350,352,y,z,14,iron)
  for i in range(12):
   a=tau*i/12
   arc(343,350,y,z,18,22,a+.013,a+.505,clay if i!=4 else red,6)
   disk(349,351,y+19.5*cos(a+.22),z+19.5*sin(a+.22),.92,ash,n=8)
  for i in range(-3,4):pad(351,y,z+i*2.9,21-abs(i)*2,1.4,slate,1.52)
  for v in (.12,.33,.56,.79):
   p=V(wing(j,0,v,0));q=V(wing(j,0,v+.12,0))
   strut(p,q,5,8,iron,1.2)
   strut(p+V((0,-2,0)),q+V((0,-2,0)),2.7,1,ice if v in (.33,.56) else al)
  finish('翼面 · 分区与回转端 '+str(j),.061)
