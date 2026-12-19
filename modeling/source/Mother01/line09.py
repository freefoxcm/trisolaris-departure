for ob in meshes():
 if '整体包覆' in ob.name or '扇形环座' in ob.name:
  j=1 if ob.name.endswith(' 1') else -1
  P=data(ob);y=P[:,1];start=357 if j>0 else 302
  P[:,1]-=.63*np.maximum(y-start-21,0)
  update(ob,P)
 if '回掠翼 · 三角' in ob.name:
  P=data(ob);y=P[:,1].copy();start=357 if ob.name.endswith(' 1') else 302
  P[:,0]*=1-.094*blend((start-y-55)/88)
  update(ob,P)
 if '舰底 · 后掠' in ob.name:
  P=data(ob);x,y,z=P.T.copy()
  f=blend((190-y)/181)
  P[:,1]+=f*(abs(x)-130)*.35
  P[:,0]*=1-.17*f
  P[:,2]+=f*(abs(x)-140)*.093
  update(ob,P)
def trimline(j,t,v,h):
 a=S((t+91)/46)
 y=(357 if j==1 else 302)+t
 x0=(395 if j==1 else 428)
 x=x0-(x0-354)*S((t+127)/42)-21*blend((-t-208)/127)
 z=(31 if j>0 else -42)+j*(65-71*a+4*blend((-t-170)/111))
 return (x+v*(45+25*blend((-t-118)/126)),y,z+h*(6.17+3*a)+j*v*(6-4*a))
def lip(j,a,c,u,v,l,h,k,n=24):
 g.loft([[trimline(j,t,(u+v)*.5+r,(l+h)*.5-s0) for r,s0 in corners(v-u,h-l,.036)] for t in np.linspace(a,c,n+1)],k)
for sn in both():
 for j in [1,-1]:
  lip(j,-316,-9,-1.26,.035,-.97,.97,ash,68)
  lip(j,-314,-13,-.37,.076,-.86,.86,clay,64)
  for a,c,k in [(-313,-266,clay),(-265,-244,red),(-243,-237,clay),(-236,-230,red),(-229,-193,clay),(-192,-150,fog),(-149,-111,clay),(-110,-72,clay),(-71,-44,fog),(-43,-18,clay)]:
   lip(j,a,c,-.12,.088,-.72,.72,k,8)
   if c-a>24:lip(j,a+3,a+9,.061,.091,-.37,-.21,ash,3)
  # concave channel between the wing spar and the fairing
  for u in [-.28,-.48]:
   pipe([trimline(j,t,u,j*1.03) for t in np.linspace(-174,-27,20)],1.08,slate,10)
  for t in [-162,-146,-79,-46]:lip(j,t,t+2,-.56,-.2,-1.25,1.25,fog,3)
  y=357 if j>0 else 302;z=31 if j>0 else -42
  for t in range(7):
   a=-pi/2+t*.371
   arc(340,358,y,z,21.1,29,a if j==1 else -a-.36,a+.36 if j==1 else -a,clay if t<5 else slate,5)
  finish('弧翼 · 连续曲边 '+str(j),.096)
 # Chevron crossing the twin aft shoulders, leaves a short central cutout.
 beam([(24,41,-244,26,11,3),(112,54,-240,111,24,7),(203,65,-230,133,49,11),(282,78,-202,159,61,12),(379,85,-145,171,44,14),(419,87,-128,162,24,7)],ash)
 beam([(28,41,-248,24,6,2),(116,51,-249,101,13,3),(203,63,-247,125,15,4),(284,73,-225,144,15,4),(383,77,-160,155,24,7),(425,79,-134,144,15,3)],fog)
 for idx,x in enumerate([27,68,109]):
  a=V((x,195+idx*10,-254));c=V((x,277+idx*6,-231))
  d=V((x,417,-140))
  strut(a,c,29,9,slate,2);strut(c,d,30,14,ash,2)
  if idx==1:
   for i in range(12):
    u=c.lerp(d,i/12);v=c.lerp(d,(i+.82)/12)
    strut(u,v,21,18,slate if i%4 else fog,1)
  else:
   t=V((0,4,-6))
   line(c+t,d+t,3.4,slate)
   for i in range(4):line(c.lerp(d,i*.21)+t,c.lerp(d,i*.21+.035)+t,4.2,al)
 for x,y,z,r in [(99,316,-209,16),(39,380,-166,12)]:
  a=V((x,y,z));n=V((0,.537,-.844))
  for h,H,rad,k in [(-26,6,r+5,iron),(5,10,r+1,slate),(9,12,r-3,al),(11,13,r-5,iron)]:
   line(a+n*h,a+n*H,rad,k,40)
 finish('舰底 · V 形腹舱过渡',.144)
