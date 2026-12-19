# Contour the heel only, pulling both chines in towards the spine.
def heel(P):
 x,y,z=P.T.copy()
 f=blend((-z-62)/190)*blend((490-y)/210)
 m0=blend((253-y)/253)
 P[:,0]=x*(1-f*(.12+.35*m0))
 P[:,1]=y+f*(49*m0-52*blend((y-145)/200))+.19*f*(abs(x)-112)
 P[:,2]=z+f*(21+22*m0+9*(1-abs(x)/227))
 return P
for ob in meshes():
 if '掠翼' not in ob.name and '翼面' not in ob.name and '发光舱沿' not in ob.name:
  update(ob,heel(data(ob)))
def heel_end(name,bv=.11):
 a=finish(name,bv);update(a,heel(data(a)));return a
for sn in both():
 # Rear island falls away like a transom down to the skeg
 beam([(-104,58,-62,101,19,6),(-49,69,-81,141,52,15),(14,72,-131,150,79,22),(102,70,-167,136,70,18)],ash)
 for i,(l,h) in enumerate([(5,34),(36,87),(90,126)]):
  a=V(((l+h)*.5,-84,-74));c=V(((l+h)*.5,41,-195))
  strut(a,c,h-l,15,iron,2)
  for p,q in [(.003,.21),(.23,.52),(.535,.68),(.7,.98)]:
   u=a.lerp(c,p);v=a.lerp(c,q)
   strut(u,v,h-l-1,18,slate if i!=1 else ash,1.8)
   if i==1:
    for j in range(5):
     t=u.lerp(v,(j+1)/6)+V((0,-7,-7))
     strut(t-V((20,0,0)),t+V((20,0,0)),2.23,3.28,al if j==1 else slate,.54)
   else:
    strut(u+V((0,-6,-6)),v+V((0,-6,-6)),10,5,ash,.55)
 for x in (34,89,128):
  a=V((x,-76,-80));c=V((x,41,-197))
  line(a,c,3.3,ash)
  for t in (.16,.27,.65,.78):line(a.lerp(c,t),a.lerp(c,t+.024),4.6,al)
 for x in [8,48,98]:
  beam([(-114,x,-42,12,12,4),(-79,x,-61,17,22,5),(-35,x,-105,20,28,6)],iron)
  box(x,-114,-43,10,2,2,ice)
 # A low swept lip under the quarter, its front edge rolls up into the side.
 beam([(-59,98,-236,93,6,2),(12,104,-250,146,16,5),(94,105,-256,207,23,7),(198,122,-256,194,24,7),(269,118,-231,153,20,5)],slate)
 beam([(-61,101,-236,93,3,1),(12,104,-252,148,7,2),(94,105,-263,210,9,2),(198,122,-263,198,11,3),(269,118,-235,158,7,2)],clay)
 for x in [62,91,122,153]:
  strut((x,-36,-240),(x,86,-213),17,8,ash,2)
  for y in [-27,-16,-5,6,17]:box(x,y,-242-.15*y,14,8,7,fog,1)
 for x in [105,138]:
  strut((x,9,-234),(x,117,-142),24,20,ash,3)
  strut((x,27,-222),(x,56,-197),27,25,slate,3)
 heel_end('后腹 · 内收尾缘与检修肋',.19)
