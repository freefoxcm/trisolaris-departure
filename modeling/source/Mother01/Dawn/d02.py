for q in list(hull.objects):
 if '前龙骨' in q.name:b.data.objects.remove(q,do_unlink=True)
def remap(a,noise,fac):
 for n in a.node_tree.nodes:
  if n.type=='TEX_NOISE' and n.location.y<-780:
   n.inputs['Scale'].default_value*=noise
  if n.type=='MIX_RGB' and n.location.y<-780:n.inputs[0].default_value=fac
  if n.type=='MAP_RANGE' and n.location.y<-780:n.inputs[3].default_value=.044;n.inputs[4].default_value=-.035
for idx in set([26,29,32,65,66,67,74,75,76,pearl,red,och,ember,graphite,surf,teal,sand]):remap(M[idx],5.1,.23 if idx not in [26,teal] else .14)
ships=hull
# Integration rail runs under the existing cheek with a low tapered inboard return.
def contour(name,bv=.136):
 ob=finish(name,bv)
 p=xyz(ob);x,y,z=p.T.copy()
 p[:,0]=side*(abs(x)+np.interp(y,[480,550,645,773,877,1000],[67,60,25,-3,-12,-30])+.254*(z+96))
 update(ob,p);return ob
for sn in both():
 beam([(501,76,-84,45,25,7),(564,78,-90,73,45,12),(623,83,-101,84,60,15),(734,87,-76,83,63,16),(982,84,-31,69,48,12)],ash)
 poly(44,113,[(544,-70),(664,-69),(645,-144),(620,-130),(593,-110)],ash,.109)
 poly(56,107,[(588,-112),(636,-110),(662,-178),(655,-176),(622,-144)],slate,.052)
 contour('前龙骨 / 内置纵肋',.48)
 for i,(a,c) in enumerate([((510,-98),(556,-104)),((557,-104),(595,-111)),((596,-111),(637,-118)),((638,-118),(696,-103)),((697,-103),(753,-89)),((754,-89),(823,-73)),((824,-73),(894,-56)),((895,-56),(950,-44))]):
  splice(73,127,a,c,10,iron)
  splice(119,129,a,c,8.6,[fog,slate,clay,slate,fog,clay,slate,fog][i])
  a=V(a);c=V(c)
  splice(128,129.8,a.lerp(c,.12),a.lerp(c,.41),2.3,ash)
  if i in [2,4,5,7]:
   for t in [.17,.24,.31,.38]:splice(129,130.1,a.lerp(c,t),a.lerp(c,t+.043),.92,warm if i==2 else ice)
 for i in range(13):
  y=559+i*26;z=-98+max(y-640,0)*.229
  pad(67,y,z,24.6,11,iron,60)
  if i in (0,1,5,8,9):shutter(127,y,z,22,9)
  else:cell(127,y,z,21,9,i in (2,6,11))
 contour('前龙骨 / 斜向灯带与收口',.08)
# The leading curb remains red, but its base gets the old charcoal return.
for ob in prow.objects:
 if '截角' in ob.name:
  me=ob.data;me.materials.append(M[slate])
  for f in me.polygons:
   x,y,z=f.center
   if z<-164 and abs(x)<49 and me.materials[f.material_index]==M[red]:f.material_index=len(me.materials)-1
  me.update()
# Keep wear at connectors and inspection strips instead of broad clouds on the white panels
for sn in both():
 for u in range(3):
  a=V((55+u*3,877,-236));c=V((85+u*2,1041,-76))
  strut(a,c,4,3,iron,.64)
  for i in range(8):
   t=(i+U(.08,.38))/8;strut(a.lerp(c,t),a.lerp(c,t+U(.015,.052)),5.8,4.1,C([slate,al,ash]),.8)
 finish('垂艏 / 包边分缝',.081)
# Replace a straight-edged line with a slack continuous cord.
ships=work
b.data.objects.remove(s.objects['手工具 · 拖缆及散落小件'],do_unlink=True)
def loose(knots,rad,k,n=14):
 pts=list(map(V,knots));way=[]
 for i in range(len(pts)-1):
  a,b0,c,d=pts[max(0,i-1)],pts[i],pts[i+1],pts[min(i+2,len(pts)-1)]
  for j in range(n):
   t=j/n
   u=b0+.5*t*(c-a+t*((2*a-5*b0+4*c-d)+t*(-a+3*b0-3*c+d)))
   u.z=max(u.z,rad+.003);way.append(tuple(u))
 cable(way+[tuple(pts[-1])],rad,k)
tube((-.865,-.21,.487),(-.972,-.21,.487),.045,rub)
tube((-.932,-.21,.487),(-.951,-.21,.487),.047,och)
loose([(-.965,-.21,.487),(-1.061,-.219,.405),(-1.108,-.325,.16),(-1.32,-.52,.031),(-1.85,-.67,.02),(-2.06,-1.03,.019),(-1.88,-1.42,.019),(-1.33,-1.54,.019),(-.85,-1.32,.019),(-.82,-.94,.019),(-1.27,-.81,.019),(-1.7,-.97,.019),(-1.77,-1.27,.019),(-1.56,-1.55,.063),(-1.05,-1.832,.023),(.17,-1.915,.019),(1.46,-1.69,.019),(2.87,-1.24,.019),(4.11,-1.08,.019),(5.5,-1.38,.019),(6.9,-1.24,.019)],.016,rub)
for i in range(2):
 a=(.078+.04*i,-.211-.12*i,1.101);c=(.43-.035*i,-.284-.117*i,1.104)
 tube(a,c,.014,surf);tube(a,V(a).lerp(V(c),.39),.023,ember if i else graphite)
for i in range(8):
 x=U(.5,.78);y=U(-.399,-.161);tube((x,y,1.079),(x,y,1.092),.017,surf,6)
g.end('工位 / 柔性电缆及量具',.00076)
# Canvas with an irregular hanging hem and tie-back.
cloth=material('隔帘 · 薄帆布',(.073,.124,.131),.024,.74,.09)
weather(M[cloth],12,.0007,.19)
b.data.objects.remove(s.objects['机库 · 收起一角的隔帘'],do_unlink=True)
def folds(u,v):
 k=math.exp(-((v-.55)*4)**2);l=math.exp(-((u-.8)*3)**2);t=75*u+1.53*sin(17*u+.83*v)+.8*sin(27*u+3*v)+1.21*sin(3.9*v+6*u)
 return at(-3.91+4.29*u-.63*k*l+.14*v*sin(u*8),5.863+(.121+.052*sin(9*u))*sin(t)+.036*sin(1.97*t)+.086*sin(12*u+5*v)+k*l*.046*sin(u*42+v*32),3.63-3.37*v+.123*v*v*sin(12*u)-.062*sin(13*pi*u)**2+.11*v*l)
sheet('隔帘 / 束起的右缘',folds,243,77,cloth,.009)
for u in (0.015,.46,.96):
 cable([tuple(V(folds(u,i/75))-V(at(0,0,0))-V((0,.008,0))) for i in range(76)],.008,sand if u>.9 else teal)
for i in [0,1]:cable([tuple(V(folds(u,.544+i*.02))-V(at(0,0,0))-V((0,.019,0))) for u in np.linspace(.74,1,36)],.028,graphite)
g.end('隔帘 / 收边和扎带',0)
# Break the floor's clean reflection with traffic scars.
for i in range(121):
 x=U(-3.2,5.33);y=U(-3.42,2.83)
 tick(at(x,y,-.005),at(x+U(-.09,.19),y+U(.043,.97),-.005),U(.003,.022),.002,C([38,38,ash,iron]))
for i in range(19):
 x=U(.94,1.68);y=U(-1.15,-.34)
 r=U(.012,.071)
 line(at(x,y,-.012),at(x,y,-.003),r,oil,11)
g.end('地坪 / 擦痕与油滴',0)
for a0 in lights.objects:
 if a0.name.startswith('手灯'):a0.data.energy=31
 if '软反射' in a0.name:a0.data.energy=41
cams[0].data.lens=43
