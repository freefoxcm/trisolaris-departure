# Unify the outer edge, turning the former second fork into a dark internal web.
for ob in meshes():
 if '回掠翼 · 三角' in ob.name:
  P=data(ob)
  j=1 if ob.name.endswith(' 1') else -1
  u=P[:,1]-(357 if j==1 else 302)
  P[:,0]*=1-.17*blend((-u-21)/87)
  for i,mat in enumerate(ob.data.materials):
   if mat in (M[pearl],M[fog],M[clay]):ob.data.materials[i]=M[ash]
  update(ob,P)
 elif '翼面' in ob.name or '掠翼 · 弦梁' in ob.name or '扇形环座' in ob.name:
  P=data(ob);x,y,z=P.T.copy()
  j=1 if '上掠翼' in ob.name or ob.name.endswith(' 1') else -1
  u=y-(357 if j==1 else 302)
  f=blend((-u-172)/169)
  P[:,1]+=f*43
  P[:,0]*=1-.105*blend((-u-18)/132)*blend((u+268)/65)
  if '扇形环座' in ob.name:
   # let the root carry the shift to the spars under the cladding
   P[:,0]*=1-.067*blend((-u-27)/112)
  update(ob,P)
 elif '舰底 · 后掠' in ob.name:
  P=data(ob);x,y,z=P.T.copy()
  f=blend((152-y)/144)
  P[:,1]+=f*(37-.25*(abs(x)-90))
  P[:,2]+=f*(126-abs(x))*.09
  update(ob,P)
for sn in both():
 for j in [1,-1]:
  # Curved exterior rim with a continuous shadow reveal along the upper edge
  def contour(a,c,v,w,l,h,k):
   rings=[]
   for t in np.linspace(a,c,max(4,int((c-a)/3.2))):
    f=S((t+92)/43)
    hh=1+1.07*math.sin(pi*min(1,max(0,(t+192)/189)))**2
    rings.append([trimline(j,t,(v+w)*.5+r,((l+h)*.5-u)*hh) for r,u in corners(w-v,h-l,.021)])
   g.loft(rings,k)
  contour(-198,-8,-1.51,.121,-1.14,1.14,ash)
  contour(-201,-12,-.28,.15,-.853,.853,clay)
  contour(-199,-17,.071,.168,-.53,.53,pearl)
  for t in [-188,-156,-121,-93,-70,-48,-32]:
   contour(t,t+.78,.05,.175,-.79,.79,slate)
   contour(t+2.2,t+6.4,.05,.174,-.39,-.28,ash)
  contour(-315,-286,-1.71,-.005,-.83,.83,slate)
  contour(-314,-302,-1.9,-.18,-.72,.72,ash)
  for i in range(4):
   contour(-311,-307,-.41-i*.25,-.26-i*.25,-.74,.76,slate)
  finish('弧翼 · 整体肩缘 '+str(j),.09)
 # deep taper rising beneath the belly and a single flush edge
 beam([(14,108,-247,167,11,3),(70,112,-238,180,26,5),(170,121,-227,184,46,9),(227,142,-220,124,41,12),(278,146,-204,79,17,6)],slate)
 poly(141,217,[(19,-243),(80,-215),(139,-194),(204,-213),(239,-222),(200,-241),(164,-250),(24,-250)],fog,.044)
 poly(109,221,[(15,-245),(159,-245),(206,-237),(241,-216),(271,-201),(261,-215),(219,-242),(170,-254),(16,-254)],clay)
 splice(213,222,(42,-249),(69,-249),8,red)
 for y in [81,109,142,173]:
  splice(210,222,(y,-243),(y+2,-254),.84,ash)
 for i in range(6):
  splice(209,219,(100+i*10,-224),(104+i*10,-215),4,slate)
 finish('腹翼 · 连续收边',.136)
 # bow inset, heavy collar, offset locks and recessed service trunk
 y=726;z=-141
 poly(61,88,[(660,-112),(691,-98),(753,-104),(796,-165),(768,-189),(710,-186)],slate,.08)
 for x,X,r,k,R0 in [(70,91,38,iron,37),(88,101,36,ash,32),(98,104,29,slate,28),(103,105,24,rub,23),(104,109,17,ash,16)]:
  disk(x,X,y,z,r,k,R0)
 for i in range(12):
  a=i*tau/12
  arc(89,101,y,z,30,35,a+.014,a+.498,clay if i!=8 else red,7)
  arc(103,108,y,z,21,25,a+.031,a+.493,slate,6)
  disk(100,102,y+32.5*cos(a+.25),z+32.5*sin(a+.25),1.04,iron,n=8)
 for i in [-1,0,1]:
  pad(105,y+i*9,z,8,25,iron,6)
  pad(110,y+i*9,z,6,17,slate,3)
  pad(112,y+i*9,z+2,4.5,3,al,2)
 poly(46,80,[(840,-82),(883,-131),(864,-218),(837,-239),(826,-221),(844,-160)],ash,.053)
 poly(69,84,[(853,-114),(870,-129),(863,-192),(840,-212),(834,-209)],iron,.03)
 for i in range(3):
  pipe([(79,862+i*3,-98),(87,862+i*3,-139),(88,849+i*3,-193),(85,836+i*3,-201),(72,804+i*3,-203)],1.35,[al,slate,ash][i])
  pipe([(83,749,-155+i*3),(90,779,-186+i*3),(82,809,-186+i*3),(72,833,-161+i*3)],1.12,[ash,slate,al][i])
 for t in range(7):
  yy=864-t*2.15
  pad(71,yy,-134-t*9,14,3,slate,19.5)
  pad(89,yy,-134-t*9,9,1.3,al,1.71)
 for x,Y,Z,w,h in [(87,802,-183,18,14),(88,779,-176,10,19),(83,842,-207,17,10),(85,859,-125,15,15),(82,822,-211,8,13)]:
  pad(59,Y,Z,w,h,iron,x-58)
  cell(x,Y,Z,w,h,w>15)
 # sliced bow chine with an accent, bounded by dark inboard sections
 poly(41,69,[(872,-249),(894,-227),(1004,-67),(970,-138),(900,-236)],ash,.06)
 for k in range(9):
  t=V((900,-222)).lerp(V((986,-96)),k/9)
  splice(33,68,t,t+V((7,10)),5.9,slate if k%3 else clay)
 finish('窄艏 · 下沉舱口与立管井',.082)
run('arc_cleanup.py')
