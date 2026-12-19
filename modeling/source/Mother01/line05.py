# Taper the root ribs into the skin and add a cambered leading edge.
for ob in meshes():
 if not any(k in ob.name for k in ['翼面','掠翼']):continue
 j=1 if ('上掠翼' in ob.name or ob.name.endswith(' 1')) else -1
 P=data(ob);x,y,z=P.T.copy();v=(abs(x)-191)/142
 t=y+(32 if j>0 else 88)-np.clip(v,0,1)*56
 f=blend((150-t)/148)
 P[:,1]+=f*(31-56*v)
 P[:,0]*=1-.084*f
 P[:,2]+=j*f*(8*v-11)
 if '翼面' in ob.name:
  for idx in range(len(P)):
   px,py,pz=P[idx]
   if (130 if j>0 else 75)<py<(338 if j>0 else 283) and 226<abs(px)<340:
    T=float(py)+(32 if j>0 else 88)-42
    stem=np.array(wing(j,T,.704,-j*.91))
    if j*(pz-stem[2])<0 and abs(float(pz)-stem[2])<21:
     P[idx,2]=stem[2]+(float(pz)-stem[2])*.51
 update(ob,P)
for sn in both():
 for j,y,z in [(1,357,31),(-1,302,-42)]:
  def local(u,v):return (y+u,z+j*v)
  # stepped collar grows from recessed base into the inboard girders
  for r,x,X,k in [(31,267,295,iron),(27,291,312,slate),(26,309,316,al),(28,317,323,ash),(23,326,330,al),(22,332,336,fog),(17,349,354,iron),(12,353,356,slate),(8,354,359,ash)]:
   disk(x,X,y,z,r,k,r*.95)
  for t in range(10):
   a=t*tau/10
   arc(321,343,y,z,23,25.7,a+.032,a+.58,slate if t%4 else al,7)
   arc(350,355,y,z,13,16,a+.11,a+.49,al,4)
   disk(353,356.1,y+14*cos(a+.31),z+14*sin(a+.31),.91,rub,n=8)
  for h in [-1,1]:
   coords=[local(7,h*14),local(30,h*12),local(71,3*h-6)]
   pipe([(339,*coords[0]),(332,*coords[1]),(304,*coords[2]),(264,y+77,z)],1.9,al)
   a=(338,*local(12,h*11));c=(292,*local(63,h*7-5))
   strut(a,c,9.5,7.1,slate,1.4)
   strut(V(a).lerp(V(c),.41),c,11.2,8.14,ash,1.4)
   disk(323,346,*local(15,h*10),4.02,fog,n=24)
   disk(345,348,*local(15,h*10),2.63,iron,n=12)
  # tension return alongside the outer curve
  yy=207 if j>0 else 152
  for k in [0,1]:
   a=(342-k*3,yy+4*k,(81-k*5) if j>0 else (-92+k*5))
   c=(345-k*3,y-14,z+5*j)
   line(a,c,1.74,al)
   line(a,V(a).lerp(V(c),.36),2.76,ash)
   line(V(a).lerp(V(c),.33),V(a).lerp(V(c),.39),3.05,slate)
   line(V(a).lerp(V(c),.82),c,2.21,slate)
   disk(301,349,a[1],a[2],3.71,ash,n=24)
   disk(348,350,a[1],a[2],1.82,al,n=12)
  for n in range(5):
   x=276+7*n
   line((x,y,z),(x,*local(19,-16)),2.12,iron)
  finish('翼根 · 扇形环座 '+str(j),.085)
