from pathlib import Path
D=Path(__file__).parent
def get(name):
 p=D/(name+'.py')
 q=D/'r3'/p.name
 if not q.exists():q.write_bytes(p.read_bytes())
 return q.read_text(encoding='utf8')
def put(name,s):
 compile(s,name,'exec')
 (D/(name+'.py')).write_text(s,encoding='utf8')
s=get('surface').replace("lamps={","lamps={'cold':((.173,.417,.714),2.4),'low':((.093,.237,.39),.918),").replace('(.43,.653,1),.48,58','(.46,.692,1),1.18,64').replace("sun('行星反射'","sun('云顶反照',(-2.4,.6,-1.5),(.514,.708,1),1.12,74)\n sun('行星反射'").replace('(.068,.081,.101)','(.102,.123,.15)').replace('(.238,.316,.441)','(.311,.419,.571)')
put('surface',s)
s=get('forge').replace('  def L(u,v,w):return (x+u*r,y-w*r,z+v*r)',"""  def L(u,v,w):return (x+u*r,y-w*r,z+v*r)
  lamp=self.C(['ice','cold','cold','blue','low'])
  for k in range(34):
   a=k*tau/34
   self.tube(L(.883*cos(a),.883*sin(a),.489),L(.842*cos(a),.842*sin(a),.619),r*.033,self.C(['cinder','pipe','patina','edge']),8)
   if k%4==2:
    self.tube(L(.796*cos(a),.796*sin(a),.561),L(.77*cos(a),.77*sin(a),.614),r*.023,'alloy',8)
""").replace(".176,.59,'ice'",".176,.59,lamp").replace(".37,'blue')],48,'ice'",".37,'blue')],64,lamp").replace(".116,.211,'edge'",".116,.211,'cinder'").replace("],32,'hot')","],32,'hot' if lamp=='ice' else lamp)").replace("if k%7==0","if k%9==0")
put('forge',s)
s=get('plates').replace('0,.19,.1,H/cnt*.32,.164','0,.128,.1,H/cnt*.32,.225').replace('.226,.124','.196,.124').replace('gap=min(.101,ww*.087,hh*.077)','gap=min(.036 if jt%3 else .069,ww*.05,hh*.05)').replace('min(.092,wa*.061,ha*.076)','min(.051,wa*.056,ha*.062)').replace('self.U(-.046,.067)','self.U(-.024,.046)')
s=s.replace('      self.fasten(','''      if tag!='Prong' and min(wa,ha)>1.47:
       self.score(panelmap,wa,ha,mat,tag,k)
      self.fasten(''')
put('plates',s)
s=get('yard').replace('z-.018,z+.012','z-.088,z+.013').replace('(d*11,y+4+t*.59,z-.73),(d*28,y+8+t*.59,z*1.14-.8)','(d*8,y+4+t*.59,z*.62),(d*33,y+8+t*.59,z*.96)').replace("    B([(y-1.48,32*d,11,3.33,1.78),(y,32*d,13.31,3.14,1.65),(y+2,32*d,12,2.93,1.83)],'graphite')","""    P(32*d,y,10.7,3.56,2.14,3.06,'dark',.829,.211,'pipe')
    for j in [-1,0,1]:
     P(32*d+j*1.86,y,13.61,.784,1.68,.848,'cobalt',.427,.169,'edge')
     for k in range(5):
      P(32*d+j*1.86,y-1.01+k*.54,14.36,.637,.15,.184,'patina' if k%3 else 'pipe',.082,.037)""")
s=s.replace("self.hatch(F,0,0,1.04,1.96,2.38,'slate' if j%2 else 'cobalt')","""if j==2:self.rack(F,0,0,1.04,1.96,2.38)
   elif j==0:self.rim(F,0,0,1.04,1.88)
   else:self.hatch(F,0,0,1.04,1.96,2.38,'dust' if j==1 else 'cobalt')
   for sign in (-1,1):
    P(sign*2.29,0,-2.67,.512,2.23,3.53,'slate',.34,.186,'pipe',F)
    for f in [-1,1]:
     self.tube(F(sign*2.29,f*1.51,.791),F(sign*2.29,f*1.51,1.18),.257,'alloy',12)""")
s=s.replace('  for j in range(3):\n   y=-36+10*j',"""  F=frame((d*76,-2,-3),X*d,V((.17,1,-.31)),V((0,.31,1)))
  P(0,0,-6.24,10.94,6.86,13.58,'cobalt',3.45,.6,'pipe',F)
  P(0,.19,6.73,9.46,5.75,1.19,'slate',1.14,.273,'edge',F)
  for x in [-6.57,6.57]:
   P(x,.33,7.85,1.48,4.64,.69,'dark',.61,.139,'alloy',F)
   self.grille(F,x,.06,8.49,1.27,4.18,10)
  self.rim(F,0,.33,7.847,3.62)
  for j in range(3):
   y=-36+10*j""")
s+="""
 def score(self,F,w,h,mat,tag,k):
  P=self.panel;U=self.U;r=self.r;C=self.C
  if r.random()>.83:return
  # Scribed angular relief around unequal inspection leaves.
  ink='cinder' if mat in ['alloy','pipe','bronze','cobalt','slate'] else 'dark' if mat not in ['dark','graphite'] else 'gap'
  side=C([-1,1]);y=U(-.36,.41)*h
  x=w*U(.26,.73)*side
  off=U(.23,.67)*side
  path=[(x,-h+.041),(x,y),(x-off,y+abs(off)),(x-off,h-.04)]
  def line(p,q,wide,m):
   a,c=p;g,j=q;t=V((c-j,g-a,0)).normalized()*wide
   self.loft([[F(u+dx,v+dy,z) for u,v in (p,q) for dx,dy in []] for z in ()],m) if False else None
   self.loft([[F(u+t.x*d,v+t.y*d,z) for u,v,d in [(a,c,-1),(g,j,-1),(g,j,1),(a,c,1)]] for z in (.324,.458)],m)
  for a,b in zip(path,path[1:]):line(a,b,U(.016,.042),ink)
  if r.random()<.79:
   line((x-off,y+abs(off)),(-side*w*.99,y+abs(off)),U(.019,.046),ink)
   if w>2.18 and h>2.18:
    j=-side*(w-.617)
    n=r.randint(3,7)
    for l in range(n):
     P(j,y+abs(off)-.37-l*.129,.325,.217 if l==0 else U(.082,.194),.043,.157,'oxide' if not l else 'stencil',.022,.009,None,F)
  if w>2.59 and h>2.1 and r.random()<.66:
   a=U(.32,.64)*h
   j=-side*U(.11,.46)*w
   P(j,-a,.319,.81,.44,.156,ink,.159,.017,None,F)
   P(j,-a,.451,.75,.386,.079,C([mat,'slate','tarnish']),.126,.023,None,F)
   for b in (-.53,.53):
    P(j+b,-a,.49,.074,.225,.084,'pipe',.04,.012,None,F)
   for l in range(9):
    P(j+U(-.76,.76),-a+U(-.51,-.344),.359,U(.019,.051),U(.027,.279),.109,C(['edge','patina','alloy']),.017,.004,None,F)
""".replace('   self.loft([[F(u+dx,v+dy,z) for u,v in (p,q) for dx,dy in []] for z in ()],m) if False else None','')
put('yard',s)
