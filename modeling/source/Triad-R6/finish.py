from optics import *
def reshape(obj):
 # Ease the squared caps into the swept blade roots in a tilted local frame.
 me=obj.data
 v=np.empty((len(me.vertices),3),np.float32);me.vertices.foreach_get('co',v.ravel())
 x,y,z=v.T
 y1=(y+2-.31*(z+3))/1.0961
 h=(z+3+.31*(y+2))/1.0961
 dx=np.abs(x)-76-.17*y1
 weight=np.clip((16-np.abs(dx))/4,0,1)*np.clip((14-np.abs(y1))/6,0,1)
 adj=np.maximum(h-3.92,0)*.409*weight
 if np.any(adj):
  v[:,2]-=adj;v[:,1]-=adj*.31;me.vertices.foreach_set('co',v.ravel());me.update()
def detail(obj,col,k,i,t,fleet,pins):
 if i==2:
  for ob in ([obj] if fleet else list(obj.children)):
   if ob.type=='MESH' and not ob.get('FX'):reshape(ob)
 mats={m.name.split('/')[-1].strip():m for m in b.data.materials if m.name.startswith('TRI ')}
 areas={key:pins() for key in ('graphite','cobalt','pipe','patina','slate','edge')}
 def plate(m,F,x,y,z,w,h,depth,cut):
  a=areas[m];off=len(a.v);cut=min(cut,w*.75,h*.65);bev=min(.094,cut*.54,depth*.33)
  for u,(dz,e) in enumerate([(0,bev),(bev,0),(depth-bev,0),(depth,bev)]):
   l=w-e;j=h-e;c=cut-e*.45
   for v,(xx,yy) in enumerate([(-l,-j+c),(-l+c,-j),(l-c,-j),(l,-j+c),(l,j-c),(l-c,j),(-l+c,j),(-l,j-c)]):
    a.v.append(F(x+xx,y+yy,z+dz));a.a.append((0,0,0))
    if u:
     p=off+8*(u-1)+v;q=off+8*(u-1)+(v+1)%8
     a.f.append((p,q,q+8,p+8))
  a.f.extend([tuple(reversed(range(off,off+8))),tuple(range(off+24,off+32))])
 for d in (-1,1):
  if i==1:
   for side in (-1,1):
    def ledge(x,y,z):return (42*d+side*8.47+x,y,z+15.57+(y-52)*.023)
    plate('graphite',ledge,0,61.36,-3.94,.63,12.88,3.94,.47)
    for b0 in (-1,1):plate('pipe',ledge,b0*.342,61.36,-.159,.125,12.48,.416,.076)
    for j in range(10):plate('cobalt',ledge,0,49.2+2.691*j,-.15,.51,.163,.431,.132)
  if i==2:
   def F(x,y,z):return (d*(76+x+.17*y),-2+y+.31*z,-3-.31*y+z)
   for sign in (-1,1):
    plate('cobalt',F,0,sign*6.13,1.23,7.57,1.371,3.488,.963)
    for j in range(6):
     plate('graphite',F,-6.09+j*2.43,sign*6.8,4.49,1.087,.55,.266,.216)
     for q in (-1,1):plate('pipe',F,-6.09+j*2.43+.668*q,sign*6.83,4.668,.13,.27,.197,.087)
   # Split ornamental cooling bands on the nacelles.
   for jj,(y,w,z0) in enumerate([(-52.91,7.65,3.1),(-47.02,8.85,3.46)]):
    for j in range(21):
     a=j*tau/21
     def band(x,y,z):return (66*d+(w+z)*cos(a)-x*sin(a),y,z0+(w+z)*sin(a)+x*cos(a))
     plate('cobalt' if j%5 else 'slate',band,0,y,-.92,w*.141,.789,1.16,.257)
     plate('pipe' if j%3 else 'patina',band,0,y,.179,w*.097,.187,.184,.116)
  if i==0:
   def rim(x,y,z):return (d*(9.2-.041*(y-62)+x),y,z+6.11-.081*(y-62))
   for y in [45.3,62.61,79.31,93.74,103.75]:
    plate('cobalt',rim,0,y,-.821,.934,.241,1.66,.177)
    for x in (-.579,.579):plate('pipe',rim,x,y,.737,.16,.162,.141,.111)
 for m,p in areas.items():
  if not p.v:continue
  ob=p.create(k+' · 壳体精修 · '+m,mats[m],obj,col,'finish')
  ob.data.polygons.foreach_set('use_smooth',np.zeros(len(ob.data.polygons),dtype=bool))
  del ob['FX'];ob['装配']='R6'
