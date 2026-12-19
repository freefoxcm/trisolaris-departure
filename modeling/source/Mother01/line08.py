# Widen the two blade planforms outward without closing the negative space between them.
for ob in meshes():
 if not any(k in ob.name for k in ['翼面','掠翼','翼根']):continue
 j=1 if '上掠翼' in ob.name or ob.name.endswith(' 1') else -1
 p=data(ob);x,y,z=p.T.copy()
 u=y-(357 if j==1 else 302);f=blend((-u-25)/204);w=blend((abs(x)-181)/125)
 p[:,0]+=np.sign(x)*w*f*(51 if j==1 else 79)
 p[:,1]+=f*(.158*(abs(x)-239)+19)
 p[:,2]+=(z-j*100-(0 if j>0 else -11))*f*blend((-u-150)/135)*.51
 p[:,2]-=j*f*w*6
 update(ob,p)
for sn in both():
 for j,y,z in [(1,357,31),(-1,302,-42)]:
  def wedge(x,X,pts,k,d=.04):poly(x,X,[(y+u,z+j*v) for u,v in pts],k,d)
  # Return the shell forward of each pivot, burying the parallel tie bars.
  wedge(226,309,[(-69,-4),(-9,-30),(54,-32),(117,-13),(135,6),(44,18),(7,27)],ash)
  wedge(268,323,[(-49,-11),(-9,-31),(65,-29),(118,3),(62,9),(7,17)],clay)
  wedge(287,336,[(-18,-9),(22,-9),(45,6),(66,4),(96,-5),(62,-21),(15,-24)],slate)
  for i in range(10):
   a=-1.88+i*.23
   arc(305,345,y,z,22,31,a if j==1 else -a-.23,a+.225 if j==1 else -a,clay if i<8 else slate,6)
   arc(340,347,y,z,24,28,a+.04 if j==1 else -a-.17,a+.17 if j==1 else -a-.04,fog,4)
  pad(314,y+52,z-j*14,36,8,ash,13,1)
  for i in range(8):pad(326,y+38+i*4,z-j*14,2.6,3.7,al if i not in [2,4] else ice,1.56)
  # Plate running inboard into the quarter shoulder
  for k in range(3):
   a=(267+k*16,y-121,z+53*j);c=(273+k*12,y-9,z-j*5)
   strut(a,c,21,21,C([ash,slate,slate]),4)
   strut(a,V(a).lerp(V(c),.43),24,26,fog,4)
   strut(V(a).lerp(V(c),.36),V(a).lerp(V(c),.4),25,28,al,3)
  finish('翼根 · 整体包覆 '+str(j),.183)
 # asymmetric facet widths outline the hollow between the skegs
 beam([(9,115,-238,130,14,4),(49,114,-223,137,40,9),(141,123,-204,156,81,17),(219,126,-190,156,78,19),(293,126,-173,112,59,15)],slate)
 poly(97,184,[(33,-239),(137,-161),(222,-159),(286,-188),(222,-230),(184,-242)],ash,.086)
 poly(116,211,[(23,-240),(146,-170),(195,-180),(232,-221),(195,-243)],fog,.065)
 poly(147,219,[(13,-244),(119,-187),(153,-188),(174,-206),(135,-205),(74,-238)],clay,.037)
 poly(151,214,[(147,-181),(229,-175),(279,-198),(239,-217),(196,-230)],slate,.039)
 splice(175,219,(66,-222),(148,-179),3.24,ash)
 for j in range(8):
  t=V((69,-219)).lerp(V((147,-179)),j/8)
  splice(209,220,t,t+V((8,4)),2,slate)
 for x in [54,84,132,168]:
  strut((x,41,-242),(x,174,-171),14,12,ash,1.5)
 for y,z,r in [(263,-166,18),(307,-148,9)]:
  disk(109,191,y,z,r,iron,n=40)
  disk(190,194,y,z,r*.81,slate,r*.71,40)
  disk(193,197,y,z,r*.51,ash,n=40)
 finish('尾腹 · 三角收边',.22)
