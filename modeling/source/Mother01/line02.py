for ob in meshes():
 if '舰尾 · 上下' in ob.name or '尾翼 · 转角' in ob.name:b.data.objects.remove(ob,do_unlink=True)
def S(u):
 return .5+.5*math.tanh(u)
def wing(j,t,v,h):
 # The hinge and the blade share a continuously twisting section.
 w=t/430
 a=S((t-265)/67);e=S((t-374)/37);d=S((t-152)/65)
 x0=191+77*d-37*e if j==1 else 164+41*d-38*e
 x1=322+32*d-46*e
 y=t-(32 if j==1 else 88)+v*(56-55*e)+math.sin(pi*v)*13*(1-a)
 x=x0+(x1-x0)*v+math.sin(w*pi)*5
 z=88+19*d-79*a+4*e+v*(18-21*a)-20*(1-v)*(1-a)
 thick=5+11*S((t-77)/48)+8*a
 return (x,y,(z if j==1 else -z-11)+h*thick*(1-.24*v))
def foil(j,l,u,v0,v1,lo,hi,k,edge=.015,n=10):
 rings=[]
 for t in np.linspace(l,u,n+1):
  rings.append([wing(j,t,(v0+v1)*.5+v,(lo+hi)*.5-h) for v,h in corners(v1-v0,hi-lo,edge)])
 g.loft(rings,k)
for sn in both():
 for j in [1,-1]:
  foil(j,0,430,0,1,-.83,.83,ash,.077,62)
  foil(j,1,410,.025,.917,-.98,.98,slate,.052,58)
  foil(j,0,403,.865,1.018,-.72,.72,clay,.064,64)
  foil(j,1,393,.93,1.029,-.59,.59,pearl,.035,60)
  foil(j,49,69,.925,1.038,-.61,.61,red,.019,6)
  foil(j,74,79,.925,1.038,-.61,.61,red,.018,3)
  for t in [79,147,224,286,340,395]:
   a=wing(j,t,.06,0);q=wing(j,t+31,-.11,-.15*j)
   strut(a,(q[0]-22,q[1],q[2]-j*34),31,19,ash,5)
  y=357 if j>0 else 302
  z=31 if j>0 else -42
  disk(214,323,y,z,31,ash,27)
  disk(312,337,y,z,24,iron,21)
  disk(330,338,y,z,18,slate,14)
  disk(337,339,y,z,11,ash)
  for t0 in range(6):
   ang=t0*pi/3
   arc(323,335,y,z,18,21,ang+.035,ang+.993,al,9)
  finish('上掠翼 · 弦梁' if j==1 else '下掠翼 · 弦梁',.23)
