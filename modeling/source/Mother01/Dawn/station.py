ember=material('工位 · 旧消防橙',(.406,.068,.018),.35,.425,.36)
sand=material('沾灰棉布',(.24,.205,.147),.04,.785,.54)
graphite=material('工位 · 发黑工具钢',(.054,.063,.068),.79,.33,.31)
surf=material('检修间 · 压轧钢',(.189,.19,.174),.73,.305,.44)
oil=material('机油 · 薄层',(.039,.034,.023),.29,.183,.4)
teal=material('旧箱 · 墨绿',(.049,.097,.102),.5,.505,.62)
lamp=glowing('工位 · 卤素灯',(1,.58,.275),38)
led=glowing('充电器 · 绿光',(.16,.78,.46),3.7)
for k in (ember,graphite,surf,teal,sand):weather(M[k],4.28,.0015,.79)
X=84.69;Y=446.32;Z=30.01
def at(x,y,z):return (X+x,Y+y,Z+z)
def block(x,y,z,w,d,h,k,c=0):box(*at(x,y,z),w,d,h,k,c)
def tube(a,c,r,k,n=20):line(at(*a),at(*c),r,k,n)
def cable(p,r,k):pipe([at(*t) for t in p],r,k,12)
def wheel(x,y,z,r,k):
 tube((x,y-.041,z),(x,y+.041,z),r,k,40)
 tube((x,y-.044,z),(x,y+.044,z),r*.65,surf,32)
 tube((x,y-.051,z),(x,y+.05,z),r*.31,iron,16)
 tube((x,y-.055,z),(x,y+.053,z),r*.18,al,6)
for x in [-.713,.7]:
 for y in [-.311,.33]:
  wheel(x,y,.132,.134,rub)
  for k in [-1,1]:strut(at(x,y+k*.052,.128),at(x+.055,y+k*.052,.302),.048,.019,ash,.006)
  tube((x+.056,y,.265),(x+.056,y,.332),.069,graphite)
block(0,0,.316,1.83,.925,.087,iron,.06)
block(0,0,.67,1.736,.87,.696,ember,.042)
block(0,-.431,.666,1.58,.036,.627,iron)
for x in [-.86,.86]:
 for y in [-.424,.424]:block(x,y,.712,.062,.063,.816,graphite,.017)
for j,(z,h) in enumerate([(.464,.182),(.642,.148),(.786,.108),(.9,.084)]):
 pull=.178 if j==2 else U(0,.009)
 block(0,-.453-pull,z,1.518,.062,h,ember,.018)
 block(0,-.494-pull,z+h*.25,1.426,.048,.031,surf,.007)
 block(0,-.52-pull,z+h*.24,1.377,.018,.013,al)
 block(.565,-.486-pull,z-.019,.188,.003,.043,sand)
 for i in range(9):block(.495+i*.009,-.489-pull,z-.019,U(.001,.006),.003,.031,graphite)
 if j==2:
  block(0,-.533,.765,1.48,.193,.02,iron)
  for x in [-.72,.72]:block(x,-.534,.781,.031,.19,.096,slate)
  for i in range(9):
   tube((-.56+i*.089,-.56,.767),(-.56+i*.089,-.56,.814),.025+i*.0017,surf)
   tube((-.56+i*.089,-.56,.813),(-.56+i*.089,-.56,.815),.013+i*.0014,iron,8)
for y in [-.42,.42]:
 block(0,y,1.034,1.88,.043,.056,al)
block(0,0,1.038,1.892,.996,.067,graphite,.055)
block(0,.01,1.073,1.81,.913,.011,surf,.045)
cable([(-.856,-.372,.904),(-1.087,-.372,.989),(-1.126,-.307,1.025),(-1.126,.33,1.025),(-1.05,.389,.99),(-.856,.389,.91)],.025,surf)
tube((-1.126,-.226,1.025),(-1.126,.228,1.025),.034,rub)
for j in range(7):
 block(-.870,.01,.516+j*.047,.021,.51,.016,iron)
 block(-.882,.01,.519+j*.047,.012,.46,.01,slate)
g.end('值班 · 推车与拉开的套筒抽屉',.004,3)
# open portable instrument case, raised lid with foam inserts
block(.341,.152,1.131,.847,.445,.111,teal,.051)
block(.341,.152,1.182,.782,.393,.03,rub,.045)
a=V(at(-.079,.353,1.195));c=a+V((.837,0,0))
for j in range(3):tube((-.014+j*.275,.351,1.174),(.113+j*.275,.351,1.174),.025,surf)
def lid(x,z,d,w,h,t,k):
 u=V(at(x,.352+.25*z-d,1.195+z))
 v=V((.5*w,0,0));m=V((0,.25,1)).normalized()*(h/2);n=V((0,-1,.25)).normalized()*(t/2)
 g.loft([[o0-v-m,o0+v-m,o0+v+m,o0-v+m] for o0 in (u-n,u+n)],k)
lid(.341,.215,0,.845,.44,.082,teal)
lid(.341,.215,.047,.773,.38,.022,rub)
for i in range(6):
 lid(.057+i*.114,.224,.063,.075,.288,.033,iron)
 lid(.057+i*.114,.244,.086,.034,.218,surf and .011,surf)
 lid(.057+i*.114,.17,.097,.049,.104,.023,graphite if i%3 else ember)
 lid(.057+i*.114,.179,.11,.045,.022,.006,och)
for x in [.074,.616]:
 block(x,-.079,1.136,.078,.033,.047,al)
 block(x,-.091,1.102,.048,.018,.079,ash)
for i in range(4):
 for j in range(2):
  u=.068+i*.174;v=.064+j*.16
  tube((u,v,1.19),(u,v,1.219),.061,surf);tube((u,v,1.218),(u,v,1.222),.04,graphite,8)
# vacuum flask, brushed lid and recessed insulating ribs
for z0,z1,r,k in [(1.077,1.1,.069,iron),(1.093,1.36,.067,slate),(1.105,1.274,.068,teal),(1.33,1.38,.066,surf),(1.378,1.398,.061,rub),(1.393,1.445,.065,al)]:
 tube((-.63,.247,z0),(-.63,.247,z1),r,k,40)
for i in range(7):tube((-.63,.247,1.139+i*.015),(-.63,.247,1.143+i*.015),.0689,graphite,36)
# angled work light
for a,c in [((.806,.31,1.068),(.982,.32,1.73)),((.982,.32,1.73),(.651,.026,1.897))]:
 tube(a,c,.014,graphite)
 for p in (a,c):tube((p[0],p[1]-.019,p[2]),(p[0],p[1]+.019,p[2]),.038,surf)
block(.633,.018,1.89,.394,.119,.064,graphite,.026)
block(.633,.018,1.851,.361,.086,.021,lamp,.009)
area('手灯 / 31',at(.63,.018,1.82),at(.215,-.115,1.097),.36,.088,18,(1,.61,.32))
g.end('检修 · 打开的量具箱和真空壶',.0022)
def sheet(name,fn,n,m,k,thick):
 me=b.data.meshes.new(name)
 me.from_pydata([fn(i/n,j/m) for j in range(m+1) for i in range(n+1)],[],[(i,i+1,i+n+2,i+n+1) for j in range(m) for i in range(j*(n+1),j*(n+1)+n)])
 me.materials.append(M[k]);me.update()
 for p0 in me.polygons:p0.use_smooth=True
 ob=b.data.objects.new(name,me);ob.parent=o;ships.objects.link(ob)
 u=ob.modifiers.new('卷边厚度','SOLIDIFY');u.thickness=thick;u.offset=0
 return ob
def rag(u,v):
 a=max(0,v-.48);w=.01*sin(24*u+5*v)+.005*sin(u*59-13*v)+.016*sin(u*13-v*3)
 return at(-.854+.662*u+.034*sin(v*9),-.066-min(v,.48)*.907-.075*math.tanh(a*12)+w*.7,1.115+w+u*.007-a*(.64+.115*cos(u*5)))
sheet('值班 · 搭在抽屉上的防油帆布',rag,63,53,sand,.003)
for i in range(2):
 a=(.078+.04*i,-.211-.12*i,1.101);c=(.43-.035*i,-.284-.117*i,1.104)
 tube(a,c,.014,surf)
 tube(a,V(a).lerp(V(c),.39),.023,ember if i else graphite)
for i in range(8):
 x=U(.5,.78);y=U(-.399,-.161)
 tube((x,y,1.079),(x,y,1.092),.017,surf,6)
# tactile cable under the cart
p=[]
for i in range(121):
 a=i/120;t=a*tau*1.72
 p.append((-.98+.57*cos(t)-.31*a,-.92+.76*sin(t)+.42*a,.024+.039*a))
cable([(-.85,-.16,.519),(-.968,-.31,.391),(-1.14,-.42,.04)]+p+[(-1.39,-1.84,.024),(-.32,-2.41,.023),(1.41,-2.53,.024),(3.82,-1.63,.026),(5.39,.52,.029)],.018,rub)
g.end('手工具 · 拖缆及散落小件',.0007)
# Portable mesh divider and a hanging quilted curtain
for x in [-3.91,-1.43,1.08]:
 block(x,5.9,1.83,.074,.08,3.64,slate)
 block(x,5.9,.09,.24,1.15,.142,iron,.054)
tube((-3.91,5.9,3.64),(1.09,5.9,3.64),.045,ash)
for x in [-2.59,.06]:
 block(x,5.95,.24,2.28,.13,.27,iron)
def curtain(u,v):
 return at(-3.91+4.56*u+.28*v*v,5.866+.132*sin(73*u+.42*sin(v*4))+.042*sin(145*u+2*v)+.051*sin(15*u+6*v),3.63-3.29*v+.042*v*sin(17*u)-.026*sin(20*u)**2)
sheet('机库 · 收起一角的隔帘',curtain,165,34,teal,.009)
for i in range(13):
 x=-3.84+i*.36
 block(x,5.9,3.601,.042,.37,.135,al)
area('维修库 / 通道反光',at(-2.71,4.34,4.39),at(-.4,.4,1.23),3.8,1.2,336,(.55,.79,1))
area('维修库 / 软反射',at(-3,-3,3.9),at(0,0,.65),2.1,2.5,74,(.94,.76,.57))
g.end('机库 · 活动屏风',.012)
v=b.data.materials['泊位 / 冷凝微粒'].copy();v.name='舱内 · 悬浮微尘'
for node in v.node_tree.nodes:
 if node.type=='MAP_RANGE':node.inputs[3].default_value=.0072
M.append(v);box(74,454,41,46,138,21.8,len(M)-1)
mist=g.end('工位 · 局部容积介质',0);mist.display_type='WIRE'
